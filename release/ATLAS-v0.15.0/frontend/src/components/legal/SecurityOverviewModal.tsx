import React from 'react';
import { LegalModal } from './LegalModal';
import { ShieldCheck, Lock, Key, Database, RefreshCw } from 'lucide-react';

interface SecurityOverviewModalProps {
  isOpen: boolean;
  onClose: () => void;
}

export const SecurityOverviewModal: React.FC<SecurityOverviewModalProps> = ({ isOpen, onClose }) => {
  return (
    <LegalModal
      isOpen={isOpen}
      onClose={onClose}
      title="Security & Data Protection Overview"
      subtitle="Technical Controls Architecture | Version 1.0.0"
    >
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        
        <div className="p-4 rounded-xl bg-slate-800/60 border border-slate-700/60 space-y-2">
          <div className="flex items-center gap-2 text-indigo-400 font-semibold">
            <Lock className="w-4 h-4" />
            <h4>Multi-Tenant Row-Level Isolation</h4>
          </div>
          <p className="text-xs text-slate-300">
            Tenant boundaries are strictly validated on every database query, vector similarity search, and tool execution.
          </p>
        </div>

        <div className="p-4 rounded-xl bg-slate-800/60 border border-slate-700/60 space-y-2">
          <div className="flex items-center gap-2 text-emerald-400 font-semibold">
            <Key className="w-4 h-4" />
            <h4>AES-256 Fernet Key Rotation</h4>
          </div>
          <p className="text-xs text-slate-300">
            Third-party connector tokens and secrets are encrypted at rest with version-prefixed master key rotation.
          </p>
        </div>

        <div className="p-4 rounded-xl bg-slate-800/60 border border-slate-700/60 space-y-2">
          <div className="flex items-center gap-2 text-cyan-400 font-semibold">
            <ShieldCheck className="w-4 h-4" />
            <h4>Deterministic AI Guardrails</h4>
          </div>
          <p className="text-xs text-slate-300">
            Real-time regex filters scrub API keys, JWTs, and database URLs from AI inputs, outputs, and system logs.
          </p>
        </div>

        <div className="p-4 rounded-xl bg-slate-800/60 border border-slate-700/60 space-y-2">
          <div className="flex items-center gap-2 text-amber-400 font-semibold">
            <Database className="w-4 h-4" />
            <h4>Disaster Recovery & SHA-256 Backups</h4>
          </div>
          <p className="text-xs text-slate-300">
            Automated compressed database backups with cryptographic checksums and sub-15 minute recovery objectives.
          </p>
        </div>

      </div>

      <section className="space-y-2 pt-2">
        <h3 className="text-base font-semibold text-white">Compliance Readiness Status</h3>
        <p className="text-xs text-slate-400 leading-relaxed">
          ATLAS is engineered according to technical principles aligned with modern data protection standards. However, official regulatory certifications (e.g. SOC 2 Type II, ISO 27001) require external third-party audits and formal organizational validation.
        </p>
      </section>
    </LegalModal>
  );
};
