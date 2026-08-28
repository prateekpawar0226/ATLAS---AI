import React, { useState, useEffect } from 'react';
import {
  Bot,
  BookOpen,
  ListTodo,
  Plug,
  Shield,
  ArrowRight,
  ArrowLeft,
  X,
  Workflow,
  Clock,
  FlaskConical,
  CheckCircle2,
  ExternalLink,
  Sparkles,
  Zap,
} from 'lucide-react';
import { updateUserPreferences } from '../services/api';

interface ProductTourProps {
  isOpen: boolean;
  onClose: () => void;
  onNavigateTab?: (tab: string) => void;
}

export const ProductTour: React.FC<ProductTourProps> = ({
  isOpen,
  onClose,
  onNavigateTab,
}) => {
  const [currentStep, setCurrentStep] = useState(0);

  const tourSteps = [
    {
      id: 'workforce',
      title: 'Autonomous AI Digital Workforce',
      subtitle: 'Specialized Departmental AI Specialists',
      badge: '99.4% SLA Adherence',
      badgeColor: '#3b82f6',
      image: '/images/workforce.jpg',
      icon: Bot,
      tab: 'employees',
      desc: 'Deploy and manage specialized AI employees equipped with persistent long-term memory, system instructions, and deterministic AST tools.',
      points: [
        'Sophia Vance (Strategy & Research) — Synthesizes market intelligence and analyst reports',
        'Ethan Walker (Cloud DevOps) — Analyzes Kubernetes, Terraform, and cloud FinOps',
        'Aria Chen (People Ops & HR) — Answers benefit, vacation, and corporate handbook policies',
        'Marcus Sterling (Security AI) — Audits SOC 2 Type II evidence and IAM access logs',
      ],
    },
    {
      id: 'tasks',
      title: 'Governed Multi-Step Task Center',
      subtitle: 'Deterministic Execution with Human Approval Gates',
      badge: '100% Governed',
      badgeColor: '#10b981',
      image: '/images/architecture.jpg',
      icon: ListTodo,
      tab: 'tasks',
      desc: 'Orchestrate complex multi-step goals with automated step decomposition, risk scoring, and mandatory cryptographic approval gates.',
      points: [
        'Autonomous step-by-step task planning with real-time execution tracking',
        'Human-in-the-loop approval checkpoint for sensitive external mutations or data exports',
        'Deterministic AST formula computation ensuring zero numerical hallucinations',
        'Live execution audit logs with timestamped latency metrics',
      ],
    },
    {
      id: 'knowledge',
      title: 'Enterprise Knowledge RAG Engine',
      subtitle: 'Multi-Tenant Vector Search & Grounding',
      badge: '1,536-dim Embeddings',
      badgeColor: '#f59e0b',
      image: '/images/governance.jpg',
      icon: BookOpen,
      tab: 'knowledge',
      desc: 'Ingest company handbooks, standard operating procedures, and technical manuals with cryptographically isolated vector partitions.',
      points: [
        'Strict tenant-isolated vector indexing with zero cross-organization leakage',
        'Sentence-level source citations directly attributed to official PDFs and Markdown files',
        'Sub-50ms cosine similarity search and relevance confidence scoring',
        'Automatic hallucination detection and ungrounded response rejection',
      ],
    },
    {
      id: 'workflows',
      title: 'Visual Workflow Node Graph Builder',
      subtitle: 'Drag-and-Drop Directed Acyclic Graph (DAG) Engine',
      badge: 'Interactive DAG',
      badgeColor: '#8b5cf6',
      image: '/images/architecture.jpg',
      icon: Workflow,
      tab: 'workflows',
      desc: 'Design, execute, and monitor automated multi-agent workflow pipelines with interactive trigger nodes, condition branches, and tool connectors.',
      points: [
        'Interactive visual node graph builder with drag-and-drop orchestration',
        'Trigger nodes supporting Webhooks, Scheduled Cron, and Employee events',
        'Conditional branching and state variable passing across pipeline steps',
        '1-Click workflow execution simulator with live node state visualization',
      ],
    },
    {
      id: 'schedules',
      title: 'Autonomous Scheduled Cron Dispatcher',
      subtitle: 'Background Agent Orchestration Engine',
      badge: '24/7 Automation',
      badgeColor: '#06b6d4',
      image: '/images/workforce.jpg',
      icon: Clock,
      tab: 'schedules',
      desc: 'Configure autonomous scheduled agent jobs using standard cron expressions to run periodic reports, health checks, and sync routines.',
      points: [
        'Full 5-field cron expression parser supporting complex recurring schedules',
        'Autonomous background task dispatcher requiring zero human intervention',
        'Detailed execution history logs with failure alerts and retry mechanics',
        'Instant manual "Trigger Now" execution override for rapid testing',
      ],
    },
    {
      id: 'connectors',
      title: 'Enterprise Business Connectors Lab',
      subtitle: 'Secure Bridges for SaaS Tools & Databases',
      badge: 'AES-256 Encrypted',
      badgeColor: '#ec4899',
      image: '/images/analytics.jpg',
      icon: Plug,
      tab: 'connectors',
      desc: 'Securely bridge external SaaS tools (Google Drive, Slack, Microsoft 365, GitHub, PostgreSQL, Webhooks) with role-based employee permissions.',
      points: [
        '8+ supported enterprise connectors with mock and live OAuth integration',
        'Granular per-employee capability permission grants (e.g. read-only vs write)',
        'Comprehensive immutable audit logging for every external API invocation',
        'Live connector diagnostic test lab with simulated error condition probes',
      ],
    },
    {
      id: 'admin_test',
      title: 'Admin Test Studio & Free Deployment Hub',
      subtitle: '1-Click Seeder, Live Smoke Suite & Cloud Blueprints',
      badge: 'Zero-Cost Deploy',
      badgeColor: '#059669',
      image: '/images/analytics.jpg',
      icon: FlaskConical,
      tab: 'admin_test',
      desc: 'Comprehensive diagnostic lab to seed synthetic data, test live connectors, run 10-point system smoke tests, and deploy to free cloud tiers.',
      points: [
        '1-Click synthetic enterprise dataset seeder and development database manager',
        '10-point end-to-end subsystem functionality smoke suite with real-time assertions',
        'Zero-Cost AI configuration guides for Google Gemini 1.5 Flash Free and Groq Free',
        'Pre-configured deployment blueprints for Render.com, Railway.app, and Vercel',
      ],
    },
    {
      id: 'security',
      title: 'SOC 2 Type II Security & Guardrails Shield',
      subtitle: 'Deterministic Threat Modeling & Secret Masking',
      badge: 'Zero Secret Leakage',
      badgeColor: '#dc2626',
      image: '/images/governance.jpg',
      icon: Shield,
      tab: 'security',
      desc: 'Continuous real-time threat interception protecting against prompt injection attacks, API key leaks, and unauthorized data queries.',
      points: [
        'Pre-execution prompt injection heuristics and jailbreak neutralization',
        'Automated regex filters scrubbing API keys, JWT tokens, and PII from responses',
        'SOC 2 Type II and ISO 27001 compliant technical audit trail',
        'Real-time security posture scoring and vulnerability monitoring',
      ],
    },
  ];

  // Keyboard navigation
  useEffect(() => {
    if (!isOpen) return;
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'ArrowRight') {
        setCurrentStep((prev) => Math.min(tourSteps.length - 1, prev + 1));
      } else if (e.key === 'ArrowLeft') {
        setCurrentStep((prev) => Math.max(0, prev - 1));
      } else if (e.key === 'Escape') {
        onClose();
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [isOpen, tourSteps.length, onClose]);

  if (!isOpen) return null;

  const step = tourSteps[currentStep];
  const Icon = step.icon;

  const handleNext = () => {
    if (currentStep < tourSteps.length - 1) {
      const next = currentStep + 1;
      setCurrentStep(next);
    } else {
      handleComplete();
    }
  };

  const handleComplete = async () => {
    try {
      await updateUserPreferences({ tour_completed: true });
    } catch (err) {
      console.warn('Could not save tour completion:', err);
    }
    onClose();
  };

  const handleJumpToTab = (tab: string) => {
    if (onNavigateTab) {
      onNavigateTab(tab);
    }
    onClose();
  };

  return (
    <div
      style={{
        position: 'fixed',
        inset: 0,
        zIndex: 9999,
        background: 'rgba(15, 23, 42, 0.75)',
        backdropFilter: 'blur(8px)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        padding: '20px',
        animation: 'fadeIn 0.2s ease',
      }}
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div
        style={{
          background: '#ffffff',
          borderRadius: '20px',
          maxWidth: '940px',
          width: '100%',
          maxHeight: '92vh',
          display: 'flex',
          flexDirection: 'column',
          boxShadow: '0 25px 50px -12px rgba(0, 0, 0, 0.35)',
          overflow: 'hidden',
          border: '1px solid #e2e8f0',
        }}
      >
        {/* Modal Header */}
        <div
          style={{
            padding: '16px 24px',
            borderBottom: '1px solid #e2e8f0',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            background: 'linear-gradient(135deg, #0f172a 0%, #1e293b 100%)',
            color: '#ffffff',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
            <div
              style={{
                width: '36px',
                height: '36px',
                borderRadius: '10px',
                background: 'linear-gradient(135deg, #3b82f6 0%, #06b6d4 100%)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                color: '#ffffff',
              }}
            >
              <Sparkles style={{ width: '18px', height: '18px' }} />
            </div>
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <h3 style={{ margin: 0, fontSize: '16px', fontWeight: 700, color: '#ffffff' }}>
                  ATLAS Product Tour & Feature Guide
                </h3>
                <span
                  style={{
                    background: 'rgba(59, 130, 246, 0.25)',
                    color: '#93c5fd',
                    padding: '2px 8px',
                    borderRadius: '12px',
                    fontSize: '11px',
                    fontWeight: 600,
                    border: '1px solid rgba(59, 130, 246, 0.4)',
                  }}
                >
                  Step {currentStep + 1} of {tourSteps.length}
                </span>
              </div>
              <span style={{ fontSize: '12px', color: '#94a3b8' }}>
                Comprehensive interactive guide with screenshot illustrations
              </span>
            </div>
          </div>

          <button
            onClick={onClose}
            style={{
              background: 'rgba(255, 255, 255, 0.1)',
              border: 'none',
              borderRadius: '8px',
              padding: '6px',
              cursor: 'pointer',
              color: '#94a3b8',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
            title="Close Tour (Esc)"
          >
            <X style={{ width: '18px', height: '18px' }} />
          </button>
        </div>

        {/* Step Selector Horizontal Bar */}
        <div
          style={{
            background: '#f8fafc',
            borderBottom: '1px solid #e2e8f0',
            padding: '8px 16px',
            display: 'flex',
            gap: '6px',
            overflowX: 'auto',
          }}
        >
          {tourSteps.map((s, idx) => {
            const isSelected = currentStep === idx;
            const StepIcon = s.icon;
            return (
              <button
                key={s.id}
                onClick={() => setCurrentStep(idx)}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '6px',
                  padding: '6px 12px',
                  borderRadius: '8px',
                  border: isSelected ? '1px solid #bfdbfe' : '1px solid transparent',
                  background: isSelected ? '#eff6ff' : 'transparent',
                  color: isSelected ? '#1d4ed8' : '#64748b',
                  fontSize: '12px',
                  fontWeight: isSelected ? 700 : 500,
                  cursor: 'pointer',
                  whiteSpace: 'nowrap',
                  transition: 'all 0.15s ease',
                }}
              >
                <StepIcon style={{ width: '13px', height: '13px' }} />
                <span>{s.title.split(' ')[0]}</span>
              </button>
            );
          })}
        </div>

        {/* Modal Body: Two-Column Layout */}
        <div
          style={{
            padding: '24px',
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(340px, 1fr))',
            gap: '24px',
            overflowY: 'auto',
            flex: 1,
          }}
        >
          {/* Left Column: Reference Screenshot & Badge Card */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            <div
              style={{
                position: 'relative',
                borderRadius: '14px',
                overflow: 'hidden',
                border: '1px solid #e2e8f0',
                boxShadow: '0 4px 14px rgba(0, 0, 0, 0.08)',
                background: '#0f172a',
                minHeight: '230px',
                maxHeight: '280px',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}
            >
              <img
                src={step.image}
                alt={step.title}
                style={{
                  width: '100%',
                  height: '100%',
                  objectFit: 'cover',
                }}
                onError={(e) => {
                  // Fallback if image fails to load
                  (e.target as HTMLElement).style.display = 'none';
                }}
              />
              <div
                style={{
                  position: 'absolute',
                  top: '12px',
                  right: '12px',
                  background: 'rgba(15, 23, 42, 0.85)',
                  backdropFilter: 'blur(4px)',
                  color: '#ffffff',
                  padding: '4px 10px',
                  borderRadius: '20px',
                  fontSize: '11px',
                  fontWeight: 700,
                  border: '1px solid rgba(255, 255, 255, 0.2)',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '5px',
                }}
              >
                <Zap style={{ width: '12px', height: '12px', color: '#facc15' }} />
                <span>{step.badge}</span>
              </div>
            </div>

            {/* Jump To Module Action Card */}
            <div
              style={{
                background: '#f8fafc',
                border: '1px solid #e2e8f0',
                borderRadius: '12px',
                padding: '14px 16px',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
              }}
            >
              <div>
                <span style={{ fontSize: '11px', color: '#64748b', fontWeight: 600, textTransform: 'uppercase' }}>
                  Live Interactive Module
                </span>
                <div style={{ fontSize: '13px', fontWeight: 600, color: '#0f172a' }}>
                  Open {step.title}
                </div>
              </div>
              <button
                onClick={() => handleJumpToTab(step.tab)}
                style={{
                  background: '#2563eb',
                  color: '#ffffff',
                  border: 'none',
                  borderRadius: '6px',
                  padding: '6px 12px',
                  fontSize: '12px',
                  fontWeight: 600,
                  cursor: 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '5px',
                }}
              >
                <span>Go to Tab</span>
                <ExternalLink style={{ width: '12px', height: '12px' }} />
              </button>
            </div>
          </div>

          {/* Right Column: Detailed Explanation & Points */}
          <div style={{ display: 'flex', flexDirection: 'column', justifyContent: 'space-between', gap: '16px' }}>
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '6px' }}>
                <div
                  style={{
                    width: '32px',
                    height: '32px',
                    borderRadius: '8px',
                    background: '#eff6ff',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    color: '#2563eb',
                  }}
                >
                  <Icon style={{ width: '16px', height: '16px' }} />
                </div>
                <div>
                  <h2 style={{ margin: 0, fontSize: '18px', fontWeight: 700, color: '#0f172a' }}>
                    {step.title}
                  </h2>
                  <span style={{ fontSize: '12px', color: '#64748b', fontWeight: 500 }}>
                    {step.subtitle}
                  </span>
                </div>
              </div>

              <p style={{ fontSize: '13px', color: '#334155', lineHeight: 1.6, marginTop: '12px', marginBottom: '16px' }}>
                {step.desc}
              </p>

              {/* Key Capabilities Bullet Points */}
              <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
                {step.points.map((pt, pIdx) => (
                  <div key={pIdx} style={{ display: 'flex', alignItems: 'flex-start', gap: '10px' }}>
                    <CheckCircle2 style={{ width: '16px', height: '16px', color: '#10b981', flexShrink: 0, marginTop: '2px' }} />
                    <span style={{ fontSize: '12.5px', color: '#475569', lineHeight: 1.45 }}>{pt}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* Modal Footer Controls */}
        <div
          style={{
            padding: '16px 24px',
            borderTop: '1px solid #e2e8f0',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            background: '#f8fafc',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
            {tourSteps.map((_, dotIdx) => (
              <button
                key={dotIdx}
                onClick={() => setCurrentStep(dotIdx)}
                style={{
                  width: currentStep === dotIdx ? '24px' : '8px',
                  height: '8px',
                  borderRadius: '4px',
                  background: currentStep === dotIdx ? '#2563eb' : '#cbd5e1',
                  border: 'none',
                  cursor: 'pointer',
                  padding: 0,
                  transition: 'all 0.2s ease',
                }}
                title={`Go to step ${dotIdx + 1}`}
              />
            ))}
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <button
              onClick={() => setCurrentStep((prev) => Math.max(0, prev - 1))}
              disabled={currentStep === 0}
              style={{
                background: '#ffffff',
                border: '1px solid #cbd5e1',
                borderRadius: '8px',
                padding: '8px 14px',
                fontSize: '13px',
                fontWeight: 600,
                color: currentStep === 0 ? '#94a3b8' : '#334155',
                cursor: currentStep === 0 ? 'not-allowed' : 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '6px',
              }}
            >
              <ArrowLeft style={{ width: '14px', height: '14px' }} />
              <span>Back</span>
            </button>

            <button
              onClick={handleNext}
              style={{
                background: 'linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%)',
                color: '#ffffff',
                border: 'none',
                borderRadius: '8px',
                padding: '8px 18px',
                fontSize: '13px',
                fontWeight: 600,
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '6px',
                boxShadow: '0 2px 8px rgba(37, 99, 235, 0.3)',
              }}
            >
              <span>{currentStep === tourSteps.length - 1 ? 'Finish Tour' : 'Next Step'}</span>
              <ArrowRight style={{ width: '14px', height: '14px' }} />
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ProductTour;
