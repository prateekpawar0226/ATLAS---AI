import React, { useState, useEffect, useCallback } from 'react';
import {
  Database,
  FlaskConical,
  Play,
  RefreshCw,
  Trash2,
  CheckCircle2,
  XCircle,
  Cloud,
  Terminal,
  Cpu,
  Bot,
  Plug,
  Shield,
  Layers,
  Sparkles,
  Zap,
  Globe,
  Copy,
  Check,
  Code2,
  Clock,
  BookOpen,
} from 'lucide-react';
import {
  getAdminStats,
  seedAdminDataset,
  resetAdminDatabase,
  testAdminConnector,
  runAdminSystemTest,
  runAllAdminSystemTests,
  getAdminDeploymentConfig,
} from '../services/api';
import {
  AdminDatasetStats,
  AdminConnectorTestResponse,
  SystemTestResult,
  AllSystemTestsResponse,
  AdminDeploymentConfigResponse,
} from '../types';

export const AdminTestStudio: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'datasets' | 'connectors' | 'functionality' | 'deployment'>('datasets');

  // Datasets State
  const [stats, setStats] = useState<AdminDatasetStats | null>(null);
  const [isStatsLoading, setIsStatsLoading] = useState(false);
  const [isSeeding, setIsSeeding] = useState(false);
  const [isResetting, setIsResetting] = useState(false);
  const [toastMessage, setToastMessage] = useState<{ type: 'success' | 'error' | 'info'; text: string } | null>(null);

  // Connectors State
  const [selectedConnector, setSelectedConnector] = useState<string>('google_drive');
  const [selectedAction, setSelectedAction] = useState<string>('list_documents');
  const [simulateCondition, setSimulateCondition] = useState<string>('NORMAL_200');
  const [connectorPayload, setConnectorPayload] = useState<string>('{\n  "query": "strategy",\n  "limit": 5\n}');
  const [isTestingConnector, setIsTestingConnector] = useState(false);
  const [connectorTestResult, setConnectorTestResult] = useState<AdminConnectorTestResponse | null>(null);

  // Functionality Tests State
  const [allTestsResult, setAllTestsResult] = useState<AllSystemTestsResponse | null>(null);
  const [runningTestId, setRunningTestId] = useState<string | null>(null);
  const [isRunningAllTests, setIsRunningAllTests] = useState(false);
  const [individualTestResults, setIndividualTestResults] = useState<Record<string, SystemTestResult>>({});

  // Deployment Config State
  const [deploymentConfig, setDeploymentConfig] = useState<AdminDeploymentConfigResponse | null>(null);
  const [copiedKey, setCopiedKey] = useState<string | null>(null);

  const showToast = (type: 'success' | 'error' | 'info', text: string) => {
    setToastMessage({ type, text });
    setTimeout(() => setToastMessage(null), 5000);
  };

  const loadStats = useCallback(async () => {
    setIsStatsLoading(true);
    try {
      const data = await getAdminStats();
      setStats(data);
    } catch (err: any) {
      console.error('Failed to load dataset stats:', err);
    } finally {
      setIsStatsLoading(false);
    }
  }, []);

  const loadDeploymentConfig = useCallback(async () => {
    try {
      const data = await getAdminDeploymentConfig();
      setDeploymentConfig(data);
    } catch (err: any) {
      console.error('Failed to load deployment config:', err);
    }
  }, []);

  useEffect(() => {
    loadStats();
    loadDeploymentConfig();
  }, [loadStats, loadDeploymentConfig]);

  const handleSeed = async (datasetType: string) => {
    setIsSeeding(true);
    try {
      const res = await seedAdminDataset(datasetType);
      showToast('success', res.message || `Successfully seeded ${datasetType}!`);
      await loadStats();
    } catch (err: any) {
      showToast('error', err.message || 'Seeding failed');
    } finally {
      setIsSeeding(false);
    }
  };

  const handleReset = async () => {
    if (!window.confirm('Are you sure you want to purge all test data? This will reset the development database to a clean slate.')) {
      return;
    }
    setIsResetting(true);
    try {
      const res = await resetAdminDatabase();
      showToast('info', res.message);
      await loadStats();
      setIndividualTestResults({});
      setAllTestsResult(null);
    } catch (err: any) {
      showToast('error', err.message || 'Reset failed');
    } finally {
      setIsResetting(false);
    }
  };

  // Preset payload updates when action changes
  const handleActionChange = (action: string) => {
    setSelectedAction(action);
    if (action === 'list_documents' || action === 'search_documents') {
      setConnectorPayload('{\n  "query": "financial",\n  "limit": 5\n}');
    } else if (action === 'post_message' || action === 'send_message') {
      setConnectorPayload('{\n  "channel_id": "C1001",\n  "content": "Diagnostic ping from ATLAS Admin Test Studio."\n}');
    } else if (action === 'list_channels') {
      setConnectorPayload('{}');
    } else if (action === 'list_events') {
      setConnectorPayload('{}');
    } else if (action === 'execute_query') {
      setConnectorPayload('{\n  "query": "SELECT id, status, created_at FROM audit_logs LIMIT 5;"\n}');
    } else if (action === 'trigger_webhook') {
      setConnectorPayload('{\n  "webhook_url": "https://api.acme.example/webhooks/atlas",\n  "event_data": {\n    "event": "test.ping",\n    "source": "admin_test_studio"\n  }\n}');
    }
  };

  const handleRunConnectorTest = async () => {
    setIsTestingConnector(true);
    setConnectorTestResult(null);
    try {
      let parsedPayload = {};
      try {
        parsedPayload = JSON.parse(connectorPayload);
      } catch {
        showToast('error', 'Invalid JSON payload. Please fix syntax.');
        setIsTestingConnector(false);
        return;
      }

      const res = await testAdminConnector({
        connector_type: selectedConnector,
        action: selectedAction,
        payload: parsedPayload,
        simulate_condition: simulateCondition,
      });
      setConnectorTestResult(res);
      if (res.status === 'PASS') {
        showToast('success', `Connector test PASSED in ${res.latency_ms}ms!`);
      } else if (res.status === 'EXPECTED_ERROR') {
        showToast('info', `Simulated condition returned expected HTTP ${res.http_status} in ${res.latency_ms}ms.`);
      } else {
        showToast('error', `Connector test returned error: ${res.error_message}`);
      }
      await loadStats();
    } catch (err: any) {
      showToast('error', err.message || 'Connector test invocation failed');
    } finally {
      setIsTestingConnector(false);
    }
  };

  const handleRunSingleTest = async (testId: string) => {
    setRunningTestId(testId);
    try {
      const res = await runAdminSystemTest(testId);
      setIndividualTestResults((prev) => ({ ...prev, [testId]: res }));
      if (res.status === 'PASS') {
        showToast('success', `${res.name} PASSED in ${res.latency_ms}ms`);
      } else {
        showToast('error', `${res.name} FAILED: ${res.details || res.error}`);
      }
    } catch (err: any) {
      showToast('error', err.message || `Test ${testId} execution failed`);
    } finally {
      setRunningTestId(null);
    }
  };

  const handleRunAllTests = async () => {
    setIsRunningAllTests(true);
    try {
      const res = await runAllAdminSystemTests();
      setAllTestsResult(res);
      const resultsMap: Record<string, SystemTestResult> = {};
      res.test_results.forEach((r) => {
        resultsMap[r.test_id] = r;
      });
      setIndividualTestResults(resultsMap);
      if (res.overall_status === 'PASS') {
        showToast('success', `All 10 Smoke Tests PASSED (${res.score_percentage}%) in ${res.total_duration_ms}ms!`);
      } else {
        showToast('error', `${res.failed_tests} tests failed out of ${res.total_tests}.`);
      }
    } catch (err: any) {
      showToast('error', err.message || 'Batch test runner failed');
    } finally {
      setIsRunningAllTests(false);
    }
  };

  const copyToClipboard = (text: string, key: string) => {
    navigator.clipboard.writeText(text);
    setCopiedKey(key);
    setTimeout(() => setCopiedKey(null), 2500);
  };

  const systemTestDefinitions = [
    {
      id: 'ai_gateway',
      name: 'AI Gateway & Multi-Key Pool Failover',
      description: 'Validates circuit breaker status, key rotation, token metering, and mock/live provider latency.',
      icon: Cpu,
    },
    {
      id: 'employee_reasoning',
      name: 'AI Employee Persona & Reasoning Engine',
      description: 'Tests multi-turn context ingestion, persona grounding, and structured executive synthesis.',
      icon: Bot,
    },
    {
      id: 'tool_execution',
      name: 'Deterministic Tool Execution Engine',
      description: 'Verifies AST-safe calculator evaluation, timezone-aware datetime, and permission enforcement.',
      icon: Code2,
    },
    {
      id: 'rag_semantic_search',
      name: 'RAG Semantic Retrieval & Grounding',
      description: 'Queries 1536-dim vectorized knowledge base, verifies cosine similarity, and validates citations.',
      icon: BookOpen,
    },
    {
      id: 'task_hitl_governance',
      name: 'Task Planning & Human-in-the-Loop Governance',
      description: 'Decomposes complex workflows, flags high-risk actions, generates approvals, and resumes safely.',
      icon: Layers,
    },
    {
      id: 'workflow_engine',
      name: 'Visual Workflow Node Graph Execution',
      description: 'Executes visual DAG pipeline with input variable resolution and deterministic node transitions.',
      icon: Zap,
    },
    {
      id: 'scheduler_cron',
      name: 'Autonomous Cron Task Dispatcher',
      description: 'Parses standard cron expressions and dispatches background worker execution threads.',
      icon: Clock,
    },
    {
      id: 'guardrails_defense',
      name: 'Safety Shield & Red-Team Guardrails',
      description: 'Evaluates prompt injection probes, API secret leakage detection, and security audit logs.',
      icon: Shield,
    },
    {
      id: 'memory_recall',
      name: 'Long-Term Memory Recall & Deduplication',
      description: 'Extracts conversational entities, deduplicates facts, and injects memories into future prompts.',
      icon: Database,
    },
    {
      id: 'multi_tenant_isolation',
      name: 'Multi-Tenant Data & Cryptographic Isolation',
      description: 'Validates strict tenant boundary partitioning across database, vectors, and API routers.',
      icon: Globe,
    },
  ];

  return (
    <div style={{ maxWidth: '1400px', margin: '0 auto', padding: '24px', display: 'flex', flexDirection: 'column', gap: '24px' }}>
      {/* Toast Notification */}
      {toastMessage && (
        <div
          style={{
            position: 'fixed',
            top: '24px',
            right: '24px',
            zIndex: 9999,
            padding: '12px 20px',
            borderRadius: '10px',
            display: 'flex',
            alignItems: 'center',
            gap: '10px',
            boxShadow: '0 10px 25px rgba(0,0,0,0.15)',
            background: toastMessage.type === 'success' ? '#10b981' : toastMessage.type === 'error' ? '#ef4444' : '#3b82f6',
            color: '#ffffff',
            fontWeight: 500,
            fontSize: '14px',
          }}
        >
          {toastMessage.type === 'success' && <CheckCircle2 style={{ width: '18px', height: '18px' }} />}
          {toastMessage.type === 'error' && <XCircle style={{ width: '18px', height: '18px' }} />}
          {toastMessage.type === 'info' && <Zap style={{ width: '18px', height: '18px' }} />}
          <span>{toastMessage.text}</span>
        </div>
      )}

      {/* Header Banner */}
      <div
        style={{
          background: 'linear-gradient(135deg, #1e293b 0%, #0f172a 100%)',
          borderRadius: '16px',
          padding: '28px 32px',
          color: '#ffffff',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          flexWrap: 'wrap',
          gap: '20px',
          boxShadow: '0 4px 20px rgba(0,0,0,0.08)',
          border: '1px solid #334155',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
          <div
            style={{
              width: '48px',
              height: '48px',
              borderRadius: '12px',
              background: 'linear-gradient(135deg, #3b82f6 0%, #06b6d4 100%)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              boxShadow: '0 4px 12px rgba(59, 130, 246, 0.4)',
            }}
          >
            <FlaskConical style={{ width: '26px', height: '26px', color: '#ffffff' }} />
          </div>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
              <h1 style={{ margin: 0, fontSize: '24px', fontWeight: 700, letterSpacing: '-0.02em' }}>
                Admin Test Studio & Deployment Hub
              </h1>
              <span
                style={{
                  background: 'rgba(59, 130, 246, 0.2)',
                  color: '#60a5fa',
                  padding: '3px 10px',
                  borderRadius: '20px',
                  fontSize: '11px',
                  fontWeight: 600,
                  border: '1px solid rgba(59, 130, 246, 0.3)',
                }}
              >
                Zero-Cost Testing
              </span>
            </div>
            <p style={{ margin: '4px 0 0', color: '#94a3b8', fontSize: '14px' }}>
              Seed realistic enterprise datasets, test live connectors, execute end-to-end functionality suites, and deploy for free.
            </p>
          </div>
        </div>

        <div style={{ display: 'flex', gap: '10px' }}>
          <button
            onClick={() => loadStats()}
            disabled={isStatsLoading}
            style={{
              background: 'rgba(255, 255, 255, 0.1)',
              border: '1px solid rgba(255, 255, 255, 0.2)',
              color: '#ffffff',
              padding: '8px 16px',
              borderRadius: '8px',
              fontSize: '13px',
              fontWeight: 500,
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              gap: '6px',
            }}
          >
            <RefreshCw style={{ width: '14px', height: '14px', animation: isStatsLoading ? 'spin 1s linear infinite' : 'none' }} />
            Refresh Stats
          </button>
          <button
            onClick={() => handleSeed('enterprise_demo')}
            disabled={isSeeding}
            style={{
              background: 'linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)',
              border: 'none',
              color: '#ffffff',
              padding: '8px 18px',
              borderRadius: '8px',
              fontSize: '13px',
              fontWeight: 600,
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              gap: '8px',
              boxShadow: '0 2px 8px rgba(37, 99, 235, 0.3)',
            }}
          >
            <Sparkles style={{ width: '15px', height: '15px' }} />
            {isSeeding ? 'Seeding...' : '1-Click Enterprise Seed'}
          </button>
        </div>
      </div>

      {/* Navigation Tabs */}
      <div
        style={{
          display: 'flex',
          gap: '8px',
          borderBottom: '1px solid #e2e8f0',
          paddingBottom: '4px',
        }}
      >
        {[
          { key: 'datasets', label: 'Sample Datasets & Database', icon: Database, count: stats?.employees },
          { key: 'connectors', label: 'Enterprise Connectors Lab', icon: Plug, count: stats?.connectors },
          { key: 'functionality', label: 'Functionality Smoke Suite', icon: FlaskConical, count: '10 Tests' },
          { key: 'deployment', label: 'Free Cloud Deployment & Git', icon: Cloud, badge: 'Free' },
        ].map((tab) => {
          const Icon = tab.icon;
          const isActive = activeTab === tab.key;
          return (
            <button
              key={tab.key}
              onClick={() => setActiveTab(tab.key as any)}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                padding: '10px 18px',
                borderRadius: '8px',
                border: 'none',
                background: isActive ? '#eff6ff' : 'transparent',
                color: isActive ? '#2563eb' : '#64748b',
                fontWeight: isActive ? 600 : 500,
                fontSize: '14px',
                cursor: 'pointer',
                transition: 'all 0.15s ease',
              }}
            >
              <Icon style={{ width: '16px', height: '16px' }} />
              <span>{tab.label}</span>
              {tab.count !== undefined && (
                <span
                  style={{
                    background: isActive ? '#dbeafe' : '#f1f5f9',
                    color: isActive ? '#1e40af' : '#64748b',
                    padding: '2px 7px',
                    borderRadius: '12px',
                    fontSize: '11px',
                    fontWeight: 600,
                  }}
                >
                  {tab.count}
                </span>
              )}
              {tab.badge && (
                <span
                  style={{
                    background: '#ecfdf5',
                    color: '#059669',
                    padding: '2px 7px',
                    borderRadius: '12px',
                    fontSize: '11px',
                    fontWeight: 600,
                  }}
                >
                  {tab.badge}
                </span>
              )}
            </button>
          );
        })}
      </div>

      {/* Tab 1: Datasets & Database */}
      {activeTab === 'datasets' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
          {/* Stats Grid */}
          <div
            style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))',
              gap: '14px',
            }}
          >
            {[
              { label: 'AI Employees', value: stats?.employees ?? 0, icon: Bot, color: '#3b82f6' },
              { label: 'Governed Tasks', value: stats?.tasks ?? 0, icon: Layers, color: '#8b5cf6' },
              { label: 'Task Steps', value: stats?.task_steps ?? 0, icon: Clock, color: '#6366f1' },
              { label: 'Knowledge Docs', value: stats?.documents ?? 0, icon: BookOpen, color: '#10b981' },
              { label: 'Vector Chunks', value: stats?.document_chunks ?? 0, icon: Zap, color: '#059669' },
              { label: 'Connectors', value: stats?.connectors ?? 0, icon: Plug, color: '#f59e0b' },
              { label: 'Memory Facts', value: stats?.memories ?? 0, icon: Database, color: '#ec4899' },
              { label: 'Organizations', value: stats?.organizations ?? 0, icon: Globe, color: '#0284c7' },
            ].map((stat, i) => {
              const Icon = stat.icon;
              return (
                <div
                  key={i}
                  style={{
                    background: '#ffffff',
                    border: '1px solid #e2e8f0',
                    borderRadius: '12px',
                    padding: '16px',
                    display: 'flex',
                    flexDirection: 'column',
                    gap: '8px',
                    boxShadow: '0 1px 3px rgba(0,0,0,0.03)',
                  }}
                >
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <span style={{ fontSize: '12px', color: '#64748b', fontWeight: 500 }}>{stat.label}</span>
                    <Icon style={{ width: '16px', height: '16px', color: stat.color }} />
                  </div>
                  <span style={{ fontSize: '24px', fontWeight: 700, color: '#0f172a' }}>{stat.value}</span>
                </div>
              );
            })}
          </div>

          {/* Quick Action Seeder Cards */}
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '20px' }}>
            {/* Card 1: Complete Enterprise Dataset */}
            <div
              style={{
                background: '#ffffff',
                border: '1px solid #e2e8f0',
                borderRadius: '14px',
                padding: '24px',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
                gap: '16px',
              }}
            >
              <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '8px' }}>
                  <div style={{ padding: '8px', background: '#eff6ff', borderRadius: '8px', color: '#2563eb' }}>
                    <Sparkles style={{ width: '20px', height: '20px' }} />
                  </div>
                  <div>
                    <h3 style={{ margin: 0, fontSize: '16px', fontWeight: 600, color: '#0f172a' }}>
                      Full Enterprise Synthetic Dataset
                    </h3>
                    <span style={{ fontSize: '12px', color: '#64748b' }}>Deterministic & Idempotent</span>
                  </div>
                </div>
                <p style={{ fontSize: '13px', color: '#475569', lineHeight: 1.5, margin: 0 }}>
                  Populates complete workforce with 6 specialized departmental AI employees (Sophia, Ethan, Aria, Marcus, Elena, Nova), 3 vectorized knowledge handbooks with 1536-dim embeddings, 3 multi-step governed tasks, 6 enterprise connectors, and long-term memories.
                </p>
              </div>
              <button
                onClick={() => handleSeed('enterprise_demo')}
                disabled={isSeeding}
                style={{
                  background: '#2563eb',
                  color: '#ffffff',
                  border: 'none',
                  borderRadius: '8px',
                  padding: '10px 16px',
                  fontSize: '13px',
                  fontWeight: 600,
                  cursor: 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  gap: '8px',
                }}
              >
                <Play style={{ width: '14px', height: '14px' }} />
                {isSeeding ? 'Seeding Database...' : 'Seed Full Enterprise Data'}
              </button>
            </div>

            {/* Card 2: Minimal Smoke Dataset */}
            <div
              style={{
                background: '#ffffff',
                border: '1px solid #e2e8f0',
                borderRadius: '14px',
                padding: '24px',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
                gap: '16px',
              }}
            >
              <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '8px' }}>
                  <div style={{ padding: '8px', background: '#f0fdf4', borderRadius: '8px', color: '#16a34a' }}>
                    <CheckCircle2 style={{ width: '20px', height: '20px' }} />
                  </div>
                  <div>
                    <h3 style={{ margin: 0, fontSize: '16px', fontWeight: 600, color: '#0f172a' }}>
                      Minimal Smoke Test Dataset
                    </h3>
                    <span style={{ fontSize: '12px', color: '#64748b' }}>Lightweight CI Baseline</span>
                  </div>
                </div>
                <p style={{ fontSize: '13px', color: '#475569', lineHeight: 1.5, margin: 0 }}>
                  Seeds minimal baseline with 1 organization, 2 AI employees, 1 sample knowledge document, and 1 connector for fast isolated smoke testing and zero memory footprint.
                </p>
              </div>
              <button
                onClick={() => handleSeed('minimal_smoke')}
                disabled={isSeeding}
                style={{
                  background: '#059669',
                  color: '#ffffff',
                  border: 'none',
                  borderRadius: '8px',
                  padding: '10px 16px',
                  fontSize: '13px',
                  fontWeight: 600,
                  cursor: 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  gap: '8px',
                }}
              >
                <Play style={{ width: '14px', height: '14px' }} />
                {isSeeding ? 'Seeding...' : 'Seed Minimal Smoke Data'}
              </button>
            </div>

            {/* Card 3: Purge & Reset Database */}
            <div
              style={{
                background: '#ffffff',
                border: '1px solid #fee2e2',
                borderRadius: '14px',
                padding: '24px',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
                gap: '16px',
              }}
            >
              <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '8px' }}>
                  <div style={{ padding: '8px', background: '#fef2f2', borderRadius: '8px', color: '#dc2626' }}>
                    <Trash2 style={{ width: '20px', height: '20px' }} />
                  </div>
                  <div>
                    <h3 style={{ margin: 0, fontSize: '16px', fontWeight: 600, color: '#991b1b' }}>
                      Purge & Reset Test Database
                    </h3>
                    <span style={{ fontSize: '12px', color: '#dc2626' }}>Clean Development Reset</span>
                  </div>
                </div>
                <p style={{ fontSize: '13px', color: '#7f1d1d', lineHeight: 1.5, margin: 0 }}>
                  Deletes all test records, employees, tasks, documents, memory entries, and connector connections from the local development database to reset to a pristine clean slate.
                </p>
              </div>
              <button
                onClick={handleReset}
                disabled={isResetting}
                style={{
                  background: '#dc2626',
                  color: '#ffffff',
                  border: 'none',
                  borderRadius: '8px',
                  padding: '10px 16px',
                  fontSize: '13px',
                  fontWeight: 600,
                  cursor: 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  gap: '8px',
                }}
              >
                <Trash2 style={{ width: '14px', height: '14px' }} />
                {isResetting ? 'Purging...' : 'Purge All Test Data'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Tab 2: Enterprise Connectors Lab */}
      {activeTab === 'connectors' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
          {/* Connector Selector Grid */}
          <div
            style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(160px, 1fr))',
              gap: '12px',
            }}
          >
            {[
              { id: 'google_drive', name: 'Google Drive', icon: '📁', category: 'Documents' },
              { id: 'slack', name: 'Slack Workspace', icon: '💬', category: 'Messaging' },
              { id: 'microsoft_graph', name: 'Microsoft 365', icon: '🏢', category: 'Productivity' },
              { id: 'calendar', name: 'Google Calendar', icon: '📅', category: 'Scheduling' },
              { id: 'github', name: 'GitHub Repos', icon: '🐙', category: 'DevOps' },
              { id: 'postgres', name: 'PostgreSQL DB', icon: '🐘', category: 'Database' },
              { id: 'webhook', name: 'Custom Webhook', icon: '⚡', category: 'REST / Events' },
            ].map((conn) => {
              const isSelected = selectedConnector === conn.id;
              return (
                <button
                  key={conn.id}
                  onClick={() => {
                    setSelectedConnector(conn.id);
                    if (conn.id === 'google_drive' || conn.id === 'microsoft_graph') {
                      handleActionChange('list_documents');
                    } else if (conn.id === 'slack') {
                      handleActionChange('post_message');
                    } else if (conn.id === 'calendar') {
                      handleActionChange('list_events');
                    } else if (conn.id === 'postgres') {
                      handleActionChange('execute_query');
                    } else if (conn.id === 'webhook') {
                      handleActionChange('trigger_webhook');
                    }
                  }}
                  style={{
                    background: isSelected ? '#eff6ff' : '#ffffff',
                    border: `1.5px solid ${isSelected ? '#3b82f6' : '#e2e8f0'}`,
                    borderRadius: '12px',
                    padding: '16px 12px',
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                    gap: '6px',
                    cursor: 'pointer',
                    transition: 'all 0.15s ease',
                  }}
                >
                  <span style={{ fontSize: '24px' }}>{conn.icon}</span>
                  <span style={{ fontSize: '13px', fontWeight: 600, color: isSelected ? '#1e40af' : '#0f172a' }}>
                    {conn.name}
                  </span>
                  <span style={{ fontSize: '11px', color: '#64748b' }}>{conn.category}</span>
                </button>
              );
            })}
          </div>

          {/* Interactive Test Workbench */}
          <div
            style={{
              background: '#ffffff',
              border: '1px solid #e2e8f0',
              borderRadius: '14px',
              padding: '24px',
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(360px, 1fr))',
              gap: '24px',
            }}
          >
            {/* Left Column: Request Configuration */}
            <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <Terminal style={{ width: '18px', height: '18px', color: '#2563eb' }} />
                <h3 style={{ margin: 0, fontSize: '16px', fontWeight: 600, color: '#0f172a' }}>
                  Test Diagnostic Configuration
                </h3>
              </div>

              {/* Action Selector */}
              <div>
                <label style={{ display: 'block', fontSize: '12px', fontWeight: 600, color: '#475569', marginBottom: '6px' }}>
                  Target Operation / Action
                </label>
                <select
                  value={selectedAction}
                  onChange={(e) => handleActionChange(e.target.value)}
                  style={{
                    width: '100%',
                    padding: '10px 12px',
                    borderRadius: '8px',
                    border: '1px solid #cbd5e1',
                    fontSize: '13px',
                    background: '#f8fafc',
                    color: '#0f172a',
                  }}
                >
                  {selectedConnector === 'google_drive' && (
                    <>
                      <option value="list_documents">list_documents (Search & List Files)</option>
                      <option value="search_documents">search_documents (Query Content)</option>
                      <option value="health_check">health_check (Connectivity & OAuth Token)</option>
                    </>
                  )}
                  {selectedConnector === 'slack' && (
                    <>
                      <option value="post_message">post_message (Post Channel Message)</option>
                      <option value="list_channels">list_channels (Fetch Slack Channels)</option>
                      <option value="health_check">health_check (API Token Validity)</option>
                    </>
                  )}
                  {selectedConnector === 'microsoft_graph' && (
                    <>
                      <option value="list_documents">list_documents (OneDrive / SharePoint Files)</option>
                      <option value="list_events">list_events (Outlook Calendar Events)</option>
                      <option value="health_check">health_check (Graph API Connectivity)</option>
                    </>
                  )}
                  {selectedConnector === 'calendar' && (
                    <>
                      <option value="list_events">list_events (Fetch Scheduled Events)</option>
                      <option value="health_check">health_check (Calendar API Status)</option>
                    </>
                  )}
                  {selectedConnector === 'postgres' && (
                    <>
                      <option value="execute_query">execute_query (Read-Only SQL Diagnostic)</option>
                      <option value="health_check">health_check (Connection Pool Ping)</option>
                    </>
                  )}
                  {selectedConnector === 'webhook' && (
                    <>
                      <option value="trigger_webhook">trigger_webhook (Signed HMAC Delivery)</option>
                      <option value="health_check">health_check (Endpoint Reachability)</option>
                    </>
                  )}
                  {selectedConnector === 'github' && (
                    <>
                      <option value="list_documents">list_documents (Query Repo Tree)</option>
                      <option value="health_check">health_check (GitHub Token Check)</option>
                    </>
                  )}
                </select>
              </div>

              {/* Simulated Fault Injection Selector */}
              <div>
                <label style={{ display: 'block', fontSize: '12px', fontWeight: 600, color: '#475569', marginBottom: '6px' }}>
                  Simulated Network / Error Condition
                </label>
                <select
                  value={simulateCondition}
                  onChange={(e) => setSimulateCondition(e.target.value)}
                  style={{
                    width: '100%',
                    padding: '10px 12px',
                    borderRadius: '8px',
                    border: '1px solid #cbd5e1',
                    fontSize: '13px',
                    background: '#f8fafc',
                    color: '#0f172a',
                  }}
                >
                  <option value="NORMAL_200">Normal 200 OK (Nominal Response)</option>
                  <option value="AUTH_ERROR_401">Simulate 401 Unauthorized (Expired Token)</option>
                  <option value="RATE_LIMIT_429">Simulate 429 Rate Limit (HTTP 429 Retry-After)</option>
                  <option value="TIMEOUT_504">Simulate 504 Gateway Timeout (Latency Spike)</option>
                  <option value="UNAVAILABLE_503">Simulate 503 Service Unavailable (Outage)</option>
                </select>
              </div>

              {/* JSON Payload Editor */}
              <div>
                <label style={{ display: 'block', fontSize: '12px', fontWeight: 600, color: '#475569', marginBottom: '6px' }}>
                  Request Payload (JSON)
                </label>
                <textarea
                  value={connectorPayload}
                  onChange={(e) => setConnectorPayload(e.target.value)}
                  rows={6}
                  style={{
                    width: '100%',
                    padding: '12px',
                    borderRadius: '8px',
                    border: '1px solid #cbd5e1',
                    fontFamily: 'monospace',
                    fontSize: '13px',
                    background: '#0f172a',
                    color: '#38bdf8',
                    resize: 'vertical',
                  }}
                />
              </div>

              <button
                onClick={handleRunConnectorTest}
                disabled={isTestingConnector}
                style={{
                  background: 'linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%)',
                  color: '#ffffff',
                  border: 'none',
                  borderRadius: '8px',
                  padding: '12px 20px',
                  fontSize: '14px',
                  fontWeight: 600,
                  cursor: 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  gap: '8px',
                  boxShadow: '0 2px 8px rgba(37, 99, 235, 0.3)',
                }}
              >
                <Play style={{ width: '16px', height: '16px' }} />
                {isTestingConnector ? 'Executing Probe...' : 'Run Connector Test Probe'}
              </button>
            </div>

            {/* Right Column: Diagnostic Response Inspector */}
            <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <Code2 style={{ width: '18px', height: '18px', color: '#10b981' }} />
                  <h3 style={{ margin: 0, fontSize: '16px', fontWeight: 600, color: '#0f172a' }}>
                    Diagnostic Response Inspector
                  </h3>
                </div>
                {connectorTestResult && (
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <span
                      style={{
                        padding: '3px 10px',
                        borderRadius: '12px',
                        fontSize: '12px',
                        fontWeight: 700,
                        background: connectorTestResult.status === 'PASS' ? '#ecfdf5' : connectorTestResult.status === 'EXPECTED_ERROR' ? '#fef3c7' : '#fee2e2',
                        color: connectorTestResult.status === 'PASS' ? '#059669' : connectorTestResult.status === 'EXPECTED_ERROR' ? '#d97706' : '#dc2626',
                        border: `1px solid ${connectorTestResult.status === 'PASS' ? '#a7f3d0' : connectorTestResult.status === 'EXPECTED_ERROR' ? '#fde68a' : '#fecaca'}`,
                      }}
                    >
                      HTTP {connectorTestResult.http_status} ({connectorTestResult.latency_ms}ms)
                    </span>
                  </div>
                )}
              </div>

              {connectorTestResult ? (
                <div
                  style={{
                    background: '#0f172a',
                    borderRadius: '10px',
                    padding: '16px',
                    color: '#f8fafc',
                    fontFamily: 'monospace',
                    fontSize: '12px',
                    maxHeight: '340px',
                    overflowY: 'auto',
                    border: '1px solid #1e293b',
                  }}
                >
                  <div style={{ color: '#94a3b8', marginBottom: '8px', borderBottom: '1px solid #1e293b', paddingBottom: '6px' }}>
                    // Connector: {connectorTestResult.connector_type} | Action: {connectorTestResult.action} | Audit Log: Recorded
                  </div>
                  <pre style={{ margin: 0, whiteSpace: 'pre-wrap', wordBreak: 'break-word', color: '#a5f3fc' }}>
                    {JSON.stringify(connectorTestResult.response || { error: connectorTestResult.error_message, class: connectorTestResult.error_class }, null, 2)}
                  </pre>
                </div>
              ) : (
                <div
                  style={{
                    background: '#f8fafc',
                    border: '1px dashed #cbd5e1',
                    borderRadius: '10px',
                    padding: '40px 20px',
                    textAlign: 'center',
                    color: '#64748b',
                    fontSize: '13px',
                  }}
                >
                  Select a connector operation and click "Run Connector Test Probe" to view real-time latency, payload structures, and audit assertions.
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Tab 3: Functionality Smoke Test Suite */}
      {activeTab === 'functionality' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
          {/* Header Scorecard */}
          <div
            style={{
              background: '#ffffff',
              border: '1px solid #e2e8f0',
              borderRadius: '14px',
              padding: '24px',
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              flexWrap: 'wrap',
              gap: '16px',
            }}
          >
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                <h3 style={{ margin: 0, fontSize: '18px', fontWeight: 700, color: '#0f172a' }}>
                  ATLAS System Functionality Smoke Suite
                </h3>
                {allTestsResult && (
                  <span
                    style={{
                      background: allTestsResult.overall_status === 'PASS' ? '#ecfdf5' : '#fee2e2',
                      color: allTestsResult.overall_status === 'PASS' ? '#059669' : '#dc2626',
                      padding: '3px 10px',
                      borderRadius: '20px',
                      fontSize: '12px',
                      fontWeight: 700,
                    }}
                  >
                    {allTestsResult.passed_tests}/{allTestsResult.total_tests} PASSED ({allTestsResult.score_percentage}%)
                  </span>
                )}
              </div>
              <p style={{ margin: '4px 0 0', fontSize: '13px', color: '#64748b' }}>
                Validates all 10 core subsystems: LLM gateway, employee persona, AST tools, RAG search, task governance, workflow graphs, cron schedules, guardrails, memory, and multi-tenant isolation.
              </p>
            </div>

            <button
              onClick={handleRunAllTests}
              disabled={isRunningAllTests}
              style={{
                background: 'linear-gradient(135deg, #10b981 0%, #059669 100%)',
                color: '#ffffff',
                border: 'none',
                borderRadius: '8px',
                padding: '10px 20px',
                fontSize: '14px',
                fontWeight: 600,
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                boxShadow: '0 2px 8px rgba(16, 185, 129, 0.3)',
              }}
            >
              <Play style={{ width: '16px', height: '16px' }} />
              {isRunningAllTests ? 'Running Smoke Suite...' : 'Run All 10 Smoke Tests (1-Click)'}
            </button>
          </div>

          {/* Test Cards List */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            {systemTestDefinitions.map((testDef) => {
              const Icon = testDef.icon;
              const result = individualTestResults[testDef.id];
              const isRunning = runningTestId === testDef.id;

              return (
                <div
                  key={testDef.id}
                  style={{
                    background: '#ffffff',
                    border: '1px solid #e2e8f0',
                    borderRadius: '12px',
                    padding: '18px 20px',
                    display: 'flex',
                    flexDirection: 'column',
                    gap: '12px',
                  }}
                >
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '12px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                      <div
                        style={{
                          width: '36px',
                          height: '36px',
                          borderRadius: '8px',
                          background: '#f1f5f9',
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'center',
                          color: '#334155',
                        }}
                      >
                        <Icon style={{ width: '18px', height: '18px' }} />
                      </div>
                      <div>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                          <span style={{ fontSize: '15px', fontWeight: 600, color: '#0f172a' }}>{testDef.name}</span>
                          {result && (
                            <span
                              style={{
                                display: 'inline-flex',
                                alignItems: 'center',
                                gap: '4px',
                                padding: '2px 8px',
                                borderRadius: '12px',
                                fontSize: '11px',
                                fontWeight: 700,
                                background: result.status === 'PASS' ? '#ecfdf5' : '#fee2e2',
                                color: result.status === 'PASS' ? '#059669' : '#dc2626',
                              }}
                            >
                              {result.status === 'PASS' ? <CheckCircle2 style={{ width: '12px', height: '12px' }} /> : <XCircle style={{ width: '12px', height: '12px' }} />}
                              {result.status} ({result.latency_ms}ms)
                            </span>
                          )}
                        </div>
                        <span style={{ fontSize: '12px', color: '#64748b' }}>{testDef.description}</span>
                      </div>
                    </div>

                    <button
                      onClick={() => handleRunSingleTest(testDef.id)}
                      disabled={isRunning || isRunningAllTests}
                      style={{
                        background: '#f8fafc',
                        border: '1px solid #cbd5e1',
                        color: '#1e293b',
                        padding: '6px 14px',
                        borderRadius: '6px',
                        fontSize: '12px',
                        fontWeight: 600,
                        cursor: 'pointer',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '6px',
                      }}
                    >
                      <Play style={{ width: '12px', height: '12px' }} />
                      {isRunning ? 'Running...' : 'Run Test'}
                    </button>
                  </div>

                  {/* Step Breakdown */}
                  {result && result.steps && result.steps.length > 0 && (
                    <div
                      style={{
                        background: '#f8fafc',
                        borderRadius: '8px',
                        padding: '12px 16px',
                        border: '1px solid #e2e8f0',
                        display: 'flex',
                        flexDirection: 'column',
                        gap: '6px',
                      }}
                    >
                      {result.steps.map((step, sIdx) => (
                        <div
                          key={sIdx}
                          style={{
                            display: 'flex',
                            alignItems: 'center',
                            gap: '8px',
                            fontSize: '12px',
                          }}
                        >
                          <CheckCircle2 style={{ width: '14px', height: '14px', color: '#10b981' }} />
                          <strong style={{ color: '#334155' }}>{step.step}:</strong>
                          <span style={{ color: '#64748b' }}>{step.details}</span>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* Tab 4: Free Cloud Deployment & Git Push Hub */}
      {activeTab === 'deployment' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
          {/* Zero-Cost AI Providers */}
          <div
            style={{
              background: '#ffffff',
              border: '1px solid #e2e8f0',
              borderRadius: '14px',
              padding: '24px',
              display: 'flex',
              flexDirection: 'column',
              gap: '16px',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
              <div style={{ padding: '8px', background: '#ecfdf5', borderRadius: '8px', color: '#059669' }}>
                <Sparkles style={{ width: '20px', height: '20px' }} />
              </div>
              <div>
                <h3 style={{ margin: 0, fontSize: '16px', fontWeight: 700, color: '#0f172a' }}>
                  Zero-Cost AI LLM Providers (No Paid Keys Required)
                </h3>
                <span style={{ fontSize: '12px', color: '#64748b' }}>
                  ATLAS works 100% out of the box with free API tiers or local offline mode
                </span>
              </div>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '16px' }}>
              {deploymentConfig?.zero_cost_ai_modes?.map((aiMode, i) => (
                <div
                  key={i}
                  style={{
                    background: '#f8fafc',
                    border: '1px solid #e2e8f0',
                    borderRadius: '10px',
                    padding: '16px',
                    display: 'flex',
                    flexDirection: 'column',
                    justifyContent: 'space-between',
                    gap: '12px',
                  }}
                >
                  <div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      <strong style={{ fontSize: '14px', color: '#0f172a' }}>{aiMode.provider}</strong>
                      <span style={{ fontSize: '11px', fontWeight: 700, color: '#059669', background: '#ecfdf5', padding: '2px 8px', borderRadius: '10px' }}>
                        {aiMode.cost}
                      </span>
                    </div>
                  </div>
                  <pre
                    style={{
                      background: '#0f172a',
                      color: '#38bdf8',
                      padding: '10px',
                      borderRadius: '6px',
                      fontSize: '11px',
                      fontFamily: 'monospace',
                      margin: 0,
                      whiteSpace: 'pre-wrap',
                    }}
                  >
                    {aiMode.env_config}
                  </pre>
                  <button
                    onClick={() => copyToClipboard(aiMode.env_config, `ai_mode_${i}`)}
                    style={{
                      background: '#ffffff',
                      border: '1px solid #cbd5e1',
                      padding: '6px 12px',
                      borderRadius: '6px',
                      fontSize: '12px',
                      fontWeight: 600,
                      cursor: 'pointer',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      gap: '6px',
                    }}
                  >
                    {copiedKey === `ai_mode_${i}` ? <Check style={{ width: '12px', height: '12px', color: '#10b981' }} /> : <Copy style={{ width: '12px', height: '12px' }} />}
                    {copiedKey === `ai_mode_${i}` ? 'Copied to Clipboard!' : 'Copy Environment Snippet'}
                  </button>
                </div>
              ))}
            </div>
          </div>

          {/* Free Server Platforms */}
          <div
            style={{
              background: '#ffffff',
              border: '1px solid #e2e8f0',
              borderRadius: '14px',
              padding: '24px',
              display: 'flex',
              flexDirection: 'column',
              gap: '16px',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
              <div style={{ padding: '8px', background: '#eff6ff', borderRadius: '8px', color: '#2563eb' }}>
                <Cloud style={{ width: '20px', height: '20px' }} />
              </div>
              <div>
                <h3 style={{ margin: 0, fontSize: '16px', fontWeight: 700, color: '#0f172a' }}>
                  Free Cloud Hosting Platforms & 1-Click Blueprints
                </h3>
                <span style={{ fontSize: '12px', color: '#64748b' }}>
                  Deploy both Frontend & Backend completely free
                </span>
              </div>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '16px' }}>
              {deploymentConfig?.supported_free_platforms?.map((plat, i) => (
                <div
                  key={i}
                  style={{
                    background: '#f8fafc',
                    border: '1px solid #e2e8f0',
                    borderRadius: '10px',
                    padding: '18px',
                    display: 'flex',
                    flexDirection: 'column',
                    justifyContent: 'space-between',
                    gap: '12px',
                  }}
                >
                  <div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      <strong style={{ fontSize: '15px', color: '#0f172a' }}>{plat.name}</strong>
                      <span style={{ fontSize: '11px', color: '#64748b' }}>~{plat.setup_time_mins} min</span>
                    </div>
                    <span style={{ fontSize: '12px', color: '#2563eb', fontWeight: 500 }}>{plat.tier}</span>
                    <p style={{ fontSize: '12px', color: '#475569', marginTop: '8px', lineHeight: 1.4 }}>
                      {plat.guide}
                    </p>
                  </div>
                  <div
                    style={{
                      background: '#ffffff',
                      border: '1px solid #e2e8f0',
                      padding: '6px 10px',
                      borderRadius: '6px',
                      fontSize: '11px',
                      fontFamily: 'monospace',
                      color: '#334155',
                    }}
                  >
                    Blueprint file: <strong>{plat.config_file}</strong>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Git Push Step-by-Step Terminal Checklist */}
          <div
            style={{
              background: '#0f172a',
              borderRadius: '14px',
              padding: '24px',
              color: '#ffffff',
              display: 'flex',
              flexDirection: 'column',
              gap: '16px',
              border: '1px solid #334155',
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                <Terminal style={{ width: '20px', height: '20px', color: '#38bdf8' }} />
                <h3 style={{ margin: 0, fontSize: '16px', fontWeight: 700, color: '#ffffff' }}>
                  Git Push & Repository Deployment Commands
                </h3>
              </div>
              <button
                onClick={() =>
                  copyToClipboard(
                    `git add .\ngit commit -m "feat: integrate admin test studio, sample datasets, connector diagnostics, and free deployment blueprints"\ngit push origin main`,
                    'git_push_script'
                  )
                }
                style={{
                  background: 'rgba(255, 255, 255, 0.1)',
                  border: '1px solid rgba(255, 255, 255, 0.2)',
                  color: '#ffffff',
                  padding: '6px 12px',
                  borderRadius: '6px',
                  fontSize: '12px',
                  fontWeight: 500,
                  cursor: 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '6px',
                }}
              >
                {copiedKey === 'git_push_script' ? <Check style={{ width: '12px', height: '12px', color: '#10b981' }} /> : <Copy style={{ width: '12px', height: '12px' }} />}
                {copiedKey === 'git_push_script' ? 'Copied Commands!' : 'Copy Push Commands'}
              </button>
            </div>

            <pre
              style={{
                background: '#020617',
                padding: '16px',
                borderRadius: '8px',
                color: '#38bdf8',
                fontSize: '13px',
                fontFamily: 'monospace',
                lineHeight: 1.6,
                margin: 0,
                overflowX: 'auto',
              }}
            >
              {`# 1. Run backend verification smoke tests
python -m pytest tests/test_admin_testing_api.py -v

# 2. Stage all changes & blueprints
git add .

# 3. Commit with semantic release message
git commit -m "feat: integrate admin test studio, sample datasets, connector diagnostics, and free deployment blueprints"

# 4. Push to your GitHub repository
git push origin main`}
            </pre>
          </div>
        </div>
      )}
    </div>
  );
};

export default AdminTestStudio;
