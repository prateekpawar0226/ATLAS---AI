import React, { useState } from 'react';
import {
  Brain,
  Search,
  Wrench,
  Shield,
  Sparkles,
  ChevronDown,
  ChevronRight,
  CheckCircle2,
  Cpu,
  Clock,
  Zap,
} from 'lucide-react';

interface ThoughtStep {
  id: string;
  phase: string;
  title: string;
  icon: React.ReactNode;
  status: 'completed' | 'in_progress' | 'standby';
  latencyMs: number;
  confidence: number;
  details: string;
  payload?: any;
}

interface TreeOfThoughtVisualizerProps {
  employeeName?: string;
  taskGoal?: string;
  defaultOpen?: boolean;
}

export const TreeOfThoughtVisualizer: React.FC<TreeOfThoughtVisualizerProps> = ({
  employeeName = 'Sophia Vance',
  taskGoal = 'Analyze enterprise market strategy and compute foreign exchange hedging model',
  defaultOpen = false,
}) => {
  const [isOpen, setIsOpen] = useState(defaultOpen);
  const [expandedStepId, setExpandedStepId] = useState<string | null>('step-3');

  const steps: ThoughtStep[] = [
    {
      id: 'step-1',
      phase: 'Step 1: Intent & Planning',
      title: 'Deconstruct Multi-Disciplinary Domain Objectives',
      icon: <Brain size={16} color="#1a73e8" />,
      status: 'completed',
      latencyMs: 38,
      confidence: 0.99,
      details: 'Identified 2 primary intents: corporate strategy synthesis and financial forex exposure modeling.',
      payload: {
        detected_domains: ['Strategy & Research', 'Financial Modeling', 'Public APIs (ECB Forex)'],
        governance_level: 'STANDARD_APPROVAL',
      },
    },
    {
      id: 'step-2',
      phase: 'Step 2: Vector RAG Grounding',
      title: 'Organization Knowledge Retrieval (Cosine Sim: 0.884)',
      icon: <Search size={16} color="#fbbc04" />,
      status: 'completed',
      latencyMs: 54,
      confidence: 0.96,
      details: 'Retrieved 3 matched chunks from "FY26 Corporate Strategy & Budget Guidance §3.2" with tenant boundary isolation.',
      payload: {
        source_doc: 'FY26 Corporate Financial Model.pdf',
        matched_chunks: 3,
        vector_dimensions: 1536,
      },
    },
    {
      id: 'step-3',
      phase: 'Step 3: Tool Execution & Public APIs',
      title: 'fetch_public_api_data("currency_exchange", "EUR,USD,GBP")',
      icon: <Wrench size={16} color="#34a853" />,
      status: 'completed',
      latencyMs: 112,
      confidence: 0.98,
      details: 'Queried open-source Frankfurter (European Central Bank) API; received EUR/USD: 1.084, USD/GBP: 0.789.',
      payload: {
        endpoint: 'https://api.frankfurter.app/latest',
        rates: { EUR: 0.922, GBP: 0.789, JPY: 156.4, INR: 83.5 },
        source: 'Frankfurter (ECB Open Data)',
      },
    },
    {
      id: 'step-4',
      phase: 'Step 4: Guardrail & Compliance Audit',
      title: 'Deterministic Prompt Injection & Secret Scrubbing',
      icon: <Shield size={16} color="#ea4335" />,
      status: 'completed',
      latencyMs: 22,
      confidence: 1.0,
      details: 'Scrubbed 0 PII entities; 0 prompt injection attack patterns detected; 100% compliance pass.',
      payload: {
        pii_entities_detected: 0,
        threat_score: 0.0,
        soc2_audit_logged: true,
      },
    },
    {
      id: 'step-5',
      phase: 'Step 5: Executive Synthesis',
      title: 'Deliver Grounded Executive Briefing with Citations',
      icon: <Sparkles size={16} color="#673ab7" />,
      status: 'completed',
      latencyMs: 45,
      confidence: 0.97,
      details: 'Generated structured response with exact sentence-level citations to handbook and live ECB exchange rates.',
      payload: {
        total_latency_ms: 271,
        token_burn: 418,
        cost_usd: '$0.00084',
      },
    },
  ];

  return (
    <div
      style={{
        background: '#ffffff',
        borderRadius: '12px',
        border: '1px solid #e0e3e7',
        overflow: 'hidden',
        boxShadow: '0 1px 3px rgba(60,64,67,0.08)',
        marginTop: '0.75rem',
      }}
    >
      {/* Header Bar */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        style={{
          width: '100%',
          padding: '0.75rem 1rem',
          background: isOpen ? '#f8fafd' : '#ffffff',
          border: 'none',
          borderBottom: isOpen ? '1px solid #e0e3e7' : 'none',
          cursor: 'pointer',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          transition: 'all 0.15s ease',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
          <div
            style={{
              width: '26px',
              height: '26px',
              borderRadius: '6px',
              background: '#e8f0fe',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            <Cpu size={14} color="#1a73e8" />
          </div>
          <span style={{ fontSize: '0.82rem', fontWeight: 700, color: '#202124' }}>
            Tree-of-Thought Reasoning Stream ({employeeName})
          </span>
          <span className="google-pill google-pill-green" style={{ fontSize: '0.68rem', padding: '0.1rem 0.45rem' }}>
            <Zap size={10} />
            <span>271ms Total Latency</span>
          </span>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: '#5f6368' }}>
          <span style={{ fontSize: '0.72rem' }}>{isOpen ? 'Collapse Tree' : 'Expand 5 Reasoning Steps'}</span>
          {isOpen ? <ChevronDown size={16} /> : <ChevronRight size={16} />}
        </div>
      </button>

      {/* Expanded Reasoning Nodes */}
      {isOpen && (
        <div style={{ padding: '1rem', background: '#f8fafd' }}>
          {taskGoal && (
            <div style={{ fontSize: '0.74rem', color: '#5f6368', marginBottom: '0.75rem', padding: '0.4rem 0.65rem', background: '#ffffff', borderRadius: '6px', border: '1px solid #e0e3e7' }}>
              <span style={{ fontWeight: 700, color: '#1a73e8' }}>Objective: </span>
              <span>{taskGoal}</span>
            </div>
          )}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.65rem' }}>
            {steps.map((step) => {
              const isExpanded = expandedStepId === step.id;
              return (
                <div
                  key={step.id}
                  style={{
                    background: '#ffffff',
                    borderRadius: '10px',
                    border: isExpanded ? '1px solid #1a73e8' : '1px solid #dadce0',
                    overflow: 'hidden',
                    transition: 'all 0.2s ease',
                  }}
                >
                  <div
                    onClick={() => setExpandedStepId(isExpanded ? null : step.id)}
                    style={{
                      padding: '0.65rem 0.85rem',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      cursor: 'pointer',
                      background: isExpanded ? '#f0f4f9' : '#ffffff',
                    }}
                  >
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
                      <div
                        style={{
                          width: '24px',
                          height: '24px',
                          borderRadius: '50%',
                          background: '#f1f3f4',
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'center',
                        }}
                      >
                        {step.icon}
                      </div>
                      <div>
                        <div style={{ fontSize: '0.7rem', fontWeight: 700, color: '#5f6368', textTransform: 'uppercase' }}>
                          {step.phase}
                        </div>
                        <div style={{ fontSize: '0.82rem', fontWeight: 600, color: '#202124' }}>
                          {step.title}
                        </div>
                      </div>
                    </div>

                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.25rem', fontSize: '0.72rem', color: '#5f6368' }}>
                        <Clock size={12} />
                        <span>{step.latencyMs}ms</span>
                      </div>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.25rem', fontSize: '0.72rem', color: '#137333', fontWeight: 600 }}>
                        <CheckCircle2 size={13} />
                        <span>{(step.confidence * 100).toFixed(0)}%</span>
                      </div>
                      {isExpanded ? <ChevronDown size={14} color="#5f6368" /> : <ChevronRight size={14} color="#5f6368" />}
                    </div>
                  </div>

                  {isExpanded && (
                    <div style={{ padding: '0.75rem 1rem', borderTop: '1px solid #e0e3e7', background: '#ffffff' }}>
                      <p style={{ fontSize: '0.8rem', color: '#3c4043', margin: '0 0 0.5rem 0', lineHeight: 1.45 }}>
                        {step.details}
                      </p>
                      {step.payload && (
                        <div
                          style={{
                            background: '#f8fafd',
                            borderRadius: '6px',
                            padding: '0.5rem 0.75rem',
                            border: '1px solid #e0e3e7',
                            fontFamily: 'var(--font-mono)',
                            fontSize: '0.72rem',
                            color: '#1a73e8',
                            overflowX: 'auto',
                          }}
                        >
                          <pre style={{ margin: 0 }}>{JSON.stringify(step.payload, null, 2)}</pre>
                        </div>
                      )}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
};
