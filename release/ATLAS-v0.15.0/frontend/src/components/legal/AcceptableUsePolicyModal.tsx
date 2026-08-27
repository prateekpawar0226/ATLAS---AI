import React from 'react';
import { LegalModal } from './LegalModal';

interface AcceptableUsePolicyModalProps {
  isOpen: boolean;
  onClose: () => void;
}

export const AcceptableUsePolicyModal: React.FC<AcceptableUsePolicyModalProps> = ({ isOpen, onClose }) => {
  return (
    <LegalModal
      isOpen={isOpen}
      onClose={onClose}
      title="Acceptable Use Policy"
      subtitle="Effective Date: August 19, 2026 | Version 1.0.0"
    >
      <section className="space-y-2">
        <h3 className="text-base font-semibold text-white">1. Prohibited Uses</h3>
        <p>
          You agree not to use ATLAS to generate malware, execute unauthorized automated cyber-attacks, bypass intellectual property controls, distribute unsolicited spam, or orchestrate harmful or illegal activities.
        </p>
      </section>

      <section className="space-y-2">
        <h3 className="text-base font-semibold text-white">2. Prompt Injection & Adversarial Testing</h3>
        <p>
          ATLAS incorporates deterministic input/output safety guardrails. Attempting to deliberately exploit prompt injection vulnerabilities or bypass multi-tenant security barriers outside authorized red-team engagements is strictly prohibited.
        </p>
      </section>

      <section className="space-y-2">
        <h3 className="text-base font-semibold text-white">3. Resource Fair Use</h3>
        <p>
          High-volume automated script interactions must adhere to API rate limits (sliding-window rate limits) and plan quotas without inducing intentional denial-of-service conditions.
        </p>
      </section>
    </LegalModal>
  );
};
