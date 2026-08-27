import React, { useState } from 'react';
import {
  Sparkles,
  Bot,
  ListTodo,
  BookOpen,
  BarChart3,
  Shield,
  CheckCircle2,
  ArrowRight,
  Globe,
  Zap,
} from 'lucide-react';

interface DemoFeatureOverviewModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSelectEmployee?: (role: string) => void;
}

export const DemoFeatureOverviewModal: React.FC<DemoFeatureOverviewModalProps> = ({
  isOpen,
  onClose,
}) => {
  const [activeTab, setActiveTab] = useState<'workforce' | 'tasks' | 'knowledge' | 'public_apis' | 'analytics' | 'security'>('workforce');

  if (!isOpen) return null;

  const features = [
    {
      id: 'workforce',
      label: 'AI Employees',
      icon: <Bot size={16} />,
      title: 'Autonomous Digital Workforce (8 Pre-Configured Roles)',
      badge: '99.4% SLA Adherence',
      badgeColor: 'google-pill-blue',
      image: '/images/workforce.jpg',
      points: [
        'Sophia Vance (Research & Strategy) — Synthesizes market reports & analyst briefings',
        'Ethan Walker (Cloud DevOps) — Analyzes Kubernetes, Terraform & latency SLAs',
        'Aria Chen (People Ops & HR) — Answers benefit, leave, and handbook policies',
        'Marcus Sterling (Security AI) — Audits SOC 2 controls, IAM logs & compliance standards',
        'Morgan Hayes (Financial Analyst) — Real-time currency forex & SaaS burn modeling',
        'Elena Rostova (Legal Counsel) — MSA redlines, GDPR audits & liability review',
      ],
    },
    {
      id: 'tasks',
      label: 'Multi-Step Tasks',
      icon: <ListTodo size={16} />,
      title: 'Deterministic Workflow Engine with Approval Gates',
      badge: '100% Governed',
      badgeColor: 'google-pill-green',
      image: '/images/architecture.jpg',
      points: [
        'Deconstructs broad prompts into discrete, auditable step-by-step executions',
        'Human-in-the-loop approval gates for sensitive actions and exports',
        'Deterministic AST formula computation ensuring zero math hallucinations',
        'Step-by-step progress tracking with real-time execution logs',
      ],
    },
    {
      id: 'knowledge',
      label: 'Knowledge RAG',
      icon: <BookOpen size={16} />,
      title: 'Multi-Tenant Vector Search & Grounding Engine',
      badge: '1,536-dim Embeddings',
      badgeColor: 'google-pill-yellow',
      image: '/images/governance.jpg',
      points: [
        'Strict organization-level vector isolation ensuring zero cross-tenant leakage',
        'Automated sentence-level citation attribution directly to company documents',
        'Hallucination and ungrounded assertion detection prior to response delivery',
        'Support for enterprise PDFs, Markdown files, and raw text handbooks',
      ],
    },
    {
      id: 'public_apis',
      label: 'Open-Source Feeds',
      icon: <Globe size={16} />,
      title: 'Real-Time Public Data Feeds (public-apis)',
      badge: '5 Zero-Auth Feeds',
      badgeColor: 'google-pill-blue',
      image: '/images/analytics.jpg',
      points: [
        'Frankfurter Currency Exchange — Live European Central Bank forex conversion',
        'Open-Meteo Weather Telemetry — High-resolution global meteorological data',
        'Wikipedia REST API — Instant grounded encyclopedic definitions and summaries',
        'GitHub Public API — Live repository stars, issues, releases, and commit telemetry',
        'Hacker News Algolia API — Real-time tracking of engineering trends and news',
      ],
    },
    {
      id: 'analytics',
      label: 'Executive Analytics',
      icon: <BarChart3 size={16} />,
      title: 'Operational Telemetry & FinOps Forecasting',
      badge: '3.4x Average ROI',
      badgeColor: 'google-pill-green',
      image: '/images/analytics.jpg',
      points: [
        'Real-time token cost awareness and departmental budget burn tracking',
        'Autonomous task resolution efficiency scoring and employee SLA monitors',
        'Continuous accuracy and response latency telemetry',
      ],
    },
    {
      id: 'security',
      label: 'Safety & Guardrails',
      icon: <Shield size={16} />,
      title: 'SOC 2 Type II Shield & Prompt Injection Defense',
      badge: 'Zero Secret Leakage',
      badgeColor: 'google-pill-red',
      image: '/images/governance.jpg',
      points: [
        'Deterministic pre-execution prompt injection defense',
        'Secret leakage filters scrubbing API keys, JWTs, and PII from responses',
        'AES-128 cryptographic encryption of all keys and connection credentials',
        'Complete immutable audit log for compliance officers and enterprise review',
      ],
    },
  ];

  const currentFeature = features.find((f) => f.id === activeTab) || features[0];

  return (
    <div className="modal-backdrop" style={{ zIndex: 1200 }}>
      <div
        className="modal-container google-card"
        style={{
          maxWidth: '860px',
          width: '95%',
          maxHeight: '90vh',
          display: 'flex',
          flexDirection: 'column',
          padding: 0,
          overflow: 'hidden',
          borderRadius: '16px',
        }}
      >
        {/* Header */}
        <div
          style={{
            padding: '1.25rem 1.75rem',
            borderBottom: '1px solid #e0e3e7',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            background: '#ffffff',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.85rem' }}>
            <div
              style={{
                width: '40px',
                height: '40px',
                borderRadius: '10px',
                background: 'linear-gradient(135deg, #1a73e8 0%, #34a853 100%)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}
            >
              <Sparkles size={22} color="#ffffff" />
            </div>
            <div>
              <h3 style={{ margin: 0, fontSize: '1.2rem', fontWeight: 700, color: '#202124' }}>
                ATLAS Enterprise System Overview
              </h3>
              <p style={{ margin: 0, fontSize: '0.82rem', color: '#5f6368' }}>
                Explore the core architecture, autonomous digital workforce, and compliance safeguards.
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            style={{
              background: '#f1f3f4',
              border: 'none',
              borderRadius: '50%',
              width: '32px',
              height: '32px',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontSize: '0.9rem',
              color: '#5f6368',
            }}
          >
            ✕
          </button>
        </div>

        {/* Feature Navigation Tabs */}
        <div
          style={{
            display: 'flex',
            borderBottom: '1px solid #e0e3e7',
            background: '#f8fafd',
            padding: '0 1rem',
            overflowX: 'auto',
          }}
        >
          {features.map((f) => (
            <button
              key={f.id}
              onClick={() => setActiveTab(f.id as any)}
              style={{
                padding: '0.85rem 1.15rem',
                border: 'none',
                background: 'none',
                fontSize: '0.84rem',
                fontWeight: 600,
                color: activeTab === f.id ? '#1a73e8' : '#5f6368',
                borderBottom: activeTab === f.id ? '2px solid #1a73e8' : '2px solid transparent',
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '0.45rem',
                whiteSpace: 'nowrap',
                transition: 'all 0.15s ease',
              }}
            >
              {f.icon}
              <span>{f.label}</span>
            </button>
          ))}
        </div>

        {/* Modal Body */}
        <div style={{ padding: '1.75rem', overflowY: 'auto', flex: 1 }}>
          <div style={{ display: 'grid', gridTemplateColumns: '1.2fr 1fr', gap: '1.5rem', alignItems: 'center' }}>
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', marginBottom: '0.5rem' }}>
                <span className={`google-pill ${currentFeature.badgeColor}`}>
                  <Zap size={12} />
                  {currentFeature.badge}
                </span>
              </div>
              <h4 style={{ fontSize: '1.15rem', fontWeight: 800, color: '#202124', margin: '0 0 0.85rem 0' }}>
                {currentFeature.title}
              </h4>

              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.65rem' }}>
                {currentFeature.points.map((pt, idx) => (
                  <div key={idx} style={{ display: 'flex', alignItems: 'flex-start', gap: '0.5rem' }}>
                    <CheckCircle2 size={16} color="#34a853" style={{ flexShrink: 0, marginTop: '0.15rem' }} />
                    <span style={{ fontSize: '0.85rem', color: '#3c4043', lineHeight: 1.45 }}>
                      {pt}
                    </span>
                  </div>
                ))}
              </div>
            </div>

            {/* 3D Visual Asset Preview */}
            <div
              className="card-3d-tilt"
              style={{
                borderRadius: '12px',
                overflow: 'hidden',
                boxShadow: '0 8px 24px rgba(60,64,67,0.12)',
                border: '1px solid #e0e3e7',
                background: '#ffffff',
              }}
            >
              <img
                src={currentFeature.image}
                alt={currentFeature.title}
                style={{ width: '100%', height: '220px', objectFit: 'cover', display: 'block' }}
              />
              <div style={{ padding: '0.75rem 1rem', background: '#f8fafd', borderTop: '1px solid #e0e3e7' }}>
                <span style={{ fontSize: '0.75rem', color: '#5f6368', fontWeight: 600 }}>
                  3D Architecture Render • {currentFeature.label}
                </span>
              </div>
            </div>
          </div>
        </div>

        {/* Modal Footer */}
        <div
          style={{
            padding: '1rem 1.75rem',
            borderTop: '1px solid #e0e3e7',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            background: '#ffffff',
          }}
        >
          <span style={{ fontSize: '0.78rem', color: '#5f6368' }}>
            Demo Workspace • All operations run with synthetic isolation.
          </span>
          <button
            onClick={onClose}
            className="google-btn-primary"
            style={{
              padding: '0.55rem 1.5rem',
              fontSize: '0.85rem',
              display: 'flex',
              alignItems: 'center',
              gap: '0.4rem',
            }}
          >
            <span>Explore Workspace</span>
            <ArrowRight size={15} />
          </button>
        </div>
      </div>
    </div>
  );
};
