import React from 'react';
import { LegalModal } from './LegalModal';

interface PrivacyPolicyModalProps {
  isOpen: boolean;
  onClose: () => void;
}

export const PrivacyPolicyModal: React.FC<PrivacyPolicyModalProps> = ({ isOpen, onClose }) => {
  return (
    <LegalModal
      isOpen={isOpen}
      onClose={onClose}
      title="Privacy Policy"
      subtitle="Effective Date: August 19, 2026 | Version 1.0.0"
    >
      <section className="space-y-2">
        <h3 className="text-base font-semibold text-white">1. Information We Collect</h3>
        <p>
          ATLAS processes information strictly necessary for operating AI employee digital workspaces, including user account credentials, organization identifiers, knowledge base documents, tool execution logs, and structured conversation histories.
        </p>
      </section>

      <section className="space-y-2">
        <h3 className="text-base font-semibold text-white">2. Multi-Tenant Data Isolation & Security</h3>
        <p>
          All customer data is isolated with row-level tenant boundary security. Customer knowledge embeddings, system instructions, and task contexts belonging to one organization are cryptographically and logically segregated from other organizations.
        </p>
      </section>

      <section className="space-y-2">
        <h3 className="text-base font-semibold text-white">3. Zero Model Training on Customer Data</h3>
        <p>
          ATLAS does not use your proprietary documents, conversations, memories, or employee instructions to train public or shared foundation models without explicit contractual agreement.
        </p>
      </section>

      <section className="space-y-2">
        <h3 className="text-base font-semibold text-white">4. Data Portability & Deletion Rights</h3>
        <p>
          Organizations maintain full sovereignty over their data. Authorized administrators may export all organization data via structured JSON/CSV archives or request permanent erasure via the in-app Privacy Center.
        </p>
      </section>

      <section className="space-y-2">
        <h3 className="text-base font-semibold text-white">5. Third-Party Integrations</h3>
        <p>
          When you connect enterprise tools (such as Google Drive, Slack, or Microsoft 365), credentials are encrypted at rest using AES-256 Fernet key rotation and are utilized strictly for tool execution authorized by organization administrators.
        </p>
      </section>
    </LegalModal>
  );
};
