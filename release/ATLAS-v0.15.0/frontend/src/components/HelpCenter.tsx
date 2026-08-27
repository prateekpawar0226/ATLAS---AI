import React, { useState } from 'react';
import {
  BookOpen,
  HelpCircle,
  ChevronDown,
  ChevronUp,
  X,
  Sparkles,
  Shield,
} from 'lucide-react';

interface HelpCenterProps {
  isOpen: boolean;
  onClose: () => void;
  onOpenSupport?: () => void;
}

export const HelpCenter: React.FC<HelpCenterProps> = ({
  isOpen,
  onClose,
  onOpenSupport,
}) => {
  const [activeTab, setActiveTab] = useState<'guides' | 'faq' | 'shortcuts'>('guides');
  const [openFaqIndex, setOpenFaqIndex] = useState<number | null>(0);

  if (!isOpen) return null;

  const faqs = [
    {
      q: 'How does ATLAS prevent AI hallucinations in employee responses?',
      a: 'ATLAS uses grounded retrieval-augmented reasoning. Before responding, employees query company knowledge documents indexed in the organization’s tenant boundary and include citations with section references.',
    },
    {
      q: 'What happens when an AI Employee attempts a high-risk tool action?',
      a: 'When an employee executes a tool designated as HIGH or CRITICAL risk (such as database mutations or external email blasts), the task execution pauses automatically and enters the Human Approval review queue.',
    },
    {
      q: 'Is my company data kept isolated from other organizations?',
      a: 'Yes. ATLAS enforces multi-tenant row-level tenant boundary isolation across all database models, search queries, document chunks, and memory embeddings. Cross-tenant access is blocked with deterministic authorization checks.',
    },
    {
      q: 'How are connector API keys and third-party credentials protected?',
      a: 'All third-party credentials and OAuth tokens are encrypted at rest using AES symmetric key encryption with key versioning and rotation safeguards.',
    },
    {
      q: 'Can I export all my organization data for compliance or migration?',
      a: 'Yes. Navigate to Settings -> Privacy & Compliance to request a clean JSON Portability Export. Password hashes and secret keys are automatically scrubbed.',
    },
  ];

  return (
    <div className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4">
      <div className="bg-[#0B1120] border border-slate-700/80 rounded-2xl w-full max-w-2xl max-h-[85vh] shadow-2xl overflow-hidden flex flex-col animate-in fade-in zoom-in-95 duration-150">
        {/* Header */}
        <div className="px-6 py-4 bg-slate-900/80 border-b border-slate-800 flex items-center justify-between">
          <div className="flex items-center space-x-2.5">
            <div className="w-8 h-8 rounded-lg bg-indigo-600/20 border border-indigo-500/30 flex items-center justify-center text-cyan-400">
              <HelpCircle className="w-4 h-4" />
            </div>
            <div>
              <h3 className="text-sm font-bold text-white">ATLAS Help & Resource Center</h3>
              <p className="text-[11px] text-slate-400">Guides, FAQs, and Operational References</p>
            </div>
          </div>

          <button onClick={onClose} className="text-slate-400 hover:text-white p-1 rounded-md">
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Tab Navigation */}
        <div className="flex border-b border-slate-800 bg-slate-950/60 px-6 pt-2 space-x-6">
          <button
            onClick={() => setActiveTab('guides')}
            className={`pb-2.5 text-xs font-semibold border-b-2 transition-all ${
              activeTab === 'guides' ? 'border-cyan-400 text-cyan-400' : 'border-transparent text-slate-400 hover:text-slate-200'
            }`}
          >
            Quickstart Guides
          </button>
          <button
            onClick={() => setActiveTab('faq')}
            className={`pb-2.5 text-xs font-semibold border-b-2 transition-all ${
              activeTab === 'faq' ? 'border-cyan-400 text-cyan-400' : 'border-transparent text-slate-400 hover:text-slate-200'
            }`}
          >
            Frequently Asked Questions
          </button>
          <button
            onClick={() => setActiveTab('shortcuts')}
            className={`pb-2.5 text-xs font-semibold border-b-2 transition-all ${
              activeTab === 'shortcuts' ? 'border-cyan-400 text-cyan-400' : 'border-transparent text-slate-400 hover:text-slate-200'
            }`}
          >
            Keyboard Shortcuts
          </button>
        </div>

        {/* Tab Body */}
        <div className="flex-1 overflow-y-auto p-6 space-y-4">
          {activeTab === 'guides' && (
            <div className="space-y-3">
              <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800 space-y-1.5">
                <div className="text-xs font-bold text-white flex items-center space-x-2">
                  <Sparkles className="w-3.5 h-3.5 text-indigo-400" />
                  <span>1. Creating and Customizing AI Employees</span>
                </div>
                <p className="text-xs text-slate-300 leading-relaxed">
                  Start with a template (e.g. HR Specialist, Customer Support) or build a custom employee. Set specific responsibilities, permitted tools, and tone instructions.
                </p>
              </div>

              <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800 space-y-1.5">
                <div className="text-xs font-bold text-white flex items-center space-x-2">
                  <BookOpen className="w-3.5 h-3.5 text-cyan-400" />
                  <span>2. Uploading & Indexing Company Documents</span>
                </div>
                <p className="text-xs text-slate-300 leading-relaxed">
                  Upload PDF, Word, or Markdown policies in the Knowledge Center. Documents are parsed and indexed with tenant isolation for grounded search.
                </p>
              </div>

              <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800 space-y-1.5">
                <div className="text-xs font-bold text-white flex items-center space-x-2">
                  <Shield className="w-3.5 h-3.5 text-emerald-400" />
                  <span>3. Managing Task Approval Gates</span>
                </div>
                <p className="text-xs text-slate-300 leading-relaxed">
                  When employees formulate action plans with high-risk tool steps, review and approve or reject them directly from the Task Center or Notifications.
                </p>
              </div>
            </div>
          )}

          {activeTab === 'faq' && (
            <div className="space-y-2">
              {faqs.map((faq, idx) => (
                <div
                  key={idx}
                  className="rounded-xl bg-slate-900/60 border border-slate-800 overflow-hidden"
                >
                  <button
                    onClick={() => setOpenFaqIndex(openFaqIndex === idx ? null : idx)}
                    className="w-full px-4 py-3 text-left flex items-center justify-between text-xs font-bold text-white hover:bg-slate-800/40"
                  >
                    <span>{faq.q}</span>
                    {openFaqIndex === idx ? (
                      <ChevronUp className="w-4 h-4 text-slate-400" />
                    ) : (
                      <ChevronDown className="w-4 h-4 text-slate-400" />
                    )}
                  </button>
                  {openFaqIndex === idx && (
                    <div className="px-4 pb-3 text-xs text-slate-300 leading-relaxed border-t border-slate-800/60 pt-2 bg-slate-950/40">
                      {faq.a}
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}

          {activeTab === 'shortcuts' && (
            <div className="space-y-3">
              <div className="p-3 bg-slate-900/60 border border-slate-800 rounded-xl flex items-center justify-between">
                <span className="text-xs text-slate-300">Open Global Search</span>
                <kbd className="px-2 py-0.5 text-xs font-mono bg-slate-800 border border-slate-700 rounded text-slate-300">
                  Ctrl + K
                </kbd>
              </div>
              <div className="p-3 bg-slate-900/60 border border-slate-800 rounded-xl flex items-center justify-between">
                <span className="text-xs text-slate-300">Close Open Modal / Dialog</span>
                <kbd className="px-2 py-0.5 text-xs font-mono bg-slate-800 border border-slate-700 rounded text-slate-300">
                  Escape
                </kbd>
              </div>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="px-6 py-3 bg-slate-900/80 border-t border-slate-800 flex items-center justify-between text-xs">
          <span className="text-slate-400">Need personalized assistance?</span>
          {onOpenSupport && (
            <button
              onClick={() => {
                onClose();
                onOpenSupport();
              }}
              className="text-cyan-400 font-semibold hover:text-cyan-300 transition-colors"
            >
              Submit Support Ticket →
            </button>
          )}
        </div>
      </div>
    </div>
  );
};
