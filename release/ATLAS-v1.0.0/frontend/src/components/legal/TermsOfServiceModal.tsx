import React from 'react';
import { LegalModal } from './LegalModal';

interface TermsOfServiceModalProps {
  isOpen: boolean;
  onClose: () => void;
}

export const TermsOfServiceModal: React.FC<TermsOfServiceModalProps> = ({ isOpen, onClose }) => {
  return (
    <LegalModal
      isOpen={isOpen}
      onClose={onClose}
      title="Terms of Service"
      subtitle="Effective Date: August 19, 2026 | Version 1.0.0"
    >
      <section className="space-y-2">
        <h3 className="text-base font-semibold text-white">1. Acceptance of Terms</h3>
        <p>
          By creating an account or accessing the ATLAS AI Employee Operating System platform, you agree to abide by these Terms of Service and all applicable commercial service agreements.
        </p>
      </section>

      <section className="space-y-2">
        <h3 className="text-base font-semibold text-white">2. AI Employee Responsibilities & Human Oversight</h3>
        <p>
          AI Employees operate autonomously within administrator-defined permission boundaries. Critical actions (such as high-risk write operations and sensitive tool calls) require explicit human-in-the-loop approval. You retain ultimate responsibility for approving operations initiated by digital employees.
        </p>
      </section>

      <section className="space-y-2">
        <h3 className="text-base font-semibold text-white">3. Commercial Subscriptions & Quota Governance</h3>
        <p>
          Commercial usage is governed by selected plan tiers, entitlement limits, and monthly token/storage quotas. Upgrades, renewals, and cancellations are managed through authorized billing settings.
        </p>
      </section>

      <section className="space-y-2">
        <h3 className="text-base font-semibold text-white">4. Availability & Service Level Objectives</h3>
        <p>
          ATLAS utilizes defensive circuit breakers, database backup engines, and automated health monitoring to maintain high platform availability and bounded disaster recovery objectives (RPO &le; 24h, RTO &le; 15m).
        </p>
      </section>
    </LegalModal>
  );
};
