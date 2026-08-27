import React, { useState } from 'react';
import { Play, LogOut, Sparkles } from 'lucide-react';
import { DemoFeatureOverviewModal } from './DemoFeatureOverviewModal';

interface DemoModeBannerProps {
  onExitDemo: () => void;
}

export const DemoModeBanner: React.FC<DemoModeBannerProps> = ({ onExitDemo }) => {
  const [showOverviewModal, setShowOverviewModal] = useState(false);

  return (
    <>
      <div
        style={{
          background: 'linear-gradient(90deg, #fef7e0 0%, #e8f0fe 50%, #e6f4ea 100%)',
          borderBottom: '1px solid #dadce0',
          padding: '0.45rem 1.25rem',
          fontSize: '0.78rem',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          zIndex: 40,
          boxShadow: '0 1px 2px rgba(60,64,67,0.06)',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem' }}>
          <span className="google-pill google-pill-yellow">
            <Play size={10} fill="#b06000" />
            <span>DEMO WORKSPACE</span>
          </span>
          <span style={{ fontWeight: 700, color: '#202124' }}>
            Acme Global Dynamics (Synthetic Workspace)
          </span>
          <span style={{ color: '#5f6368' }}>
            • Pre-seeded 8 AI employees, workflows, open public APIs, and knowledge base.
          </span>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
          <button
            onClick={() => setShowOverviewModal(true)}
            style={{
              padding: '0.35rem 0.85rem',
              background: '#ffffff',
              border: '1px solid #1a73e8',
              borderRadius: '8px',
              color: '#1a73e8',
              fontWeight: 700,
              fontSize: '0.75rem',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              gap: '0.35rem',
              boxShadow: '0 1px 2px rgba(26,115,232,0.15)',
            }}
          >
            <Sparkles size={13} />
            <span>Overview of Features</span>
          </button>

          <button
            onClick={onExitDemo}
            style={{
              padding: '0.35rem 0.75rem',
              background: '#ffffff',
              border: '1px solid #dadce0',
              borderRadius: '8px',
              color: '#5f6368',
              fontWeight: 600,
              fontSize: '0.75rem',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              gap: '0.35rem',
            }}
          >
            <span>Exit Demo</span>
            <LogOut size={12} />
          </button>
        </div>
      </div>

      <DemoFeatureOverviewModal
        isOpen={showOverviewModal}
        onClose={() => setShowOverviewModal(false)}
      />
    </>
  );
};
