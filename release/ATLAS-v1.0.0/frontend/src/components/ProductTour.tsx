import React, { useState } from 'react';
import {
  Bot,
  BookOpen,
  ListTodo,
  Plug,
  Shield,
  ArrowRight,
  ArrowLeft,
  X,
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

  if (!isOpen) return null;

  const tourSteps = [
    {
      title: 'AI Employees Hub',
      desc: 'Create, configure, and monitor specialized digital workers tailored to specific business roles (HR, Support, Research, Operations).',
      icon: Bot,
      tab: 'employees',
    },
    {
      title: 'Company Knowledge & Grounding',
      desc: 'Upload official handbooks, policies, and standard operating procedures. AI employees ground their reasoning and cite sources directly.',
      icon: BookOpen,
      tab: 'knowledge',
    },
    {
      title: 'Governed Task Orchestration',
      desc: 'Assign complex multi-step goals. High-risk actions (mutations, external messaging) automatically pause for manager approval.',
      icon: ListTodo,
      tab: 'tasks',
    },
    {
      title: 'Enterprise Business Connectors',
      desc: 'Securely link organizational tools like Slack, Google Drive, and Microsoft 365 with AES-encrypted credential storage.',
      icon: Plug,
      tab: 'connectors',
    },
    {
      title: 'Security, Privacy & Posture',
      desc: 'Inspect real-time technical security scores, review audit logs, and trigger clean data portability exports anytime.',
      icon: Shield,
      tab: 'security',
    },
  ];

  const step = tourSteps[currentStep];
  const Icon = step.icon;

  const handleNext = () => {
    if (currentStep < tourSteps.length - 1) {
      const next = currentStep + 1;
      setCurrentStep(next);
      if (onNavigateTab && tourSteps[next].tab) {
        onNavigateTab(tourSteps[next].tab);
      }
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

  return (
    <div className="fixed bottom-6 right-6 z-50 max-w-sm w-full bg-[#0B1120] border border-indigo-500/40 rounded-2xl shadow-2xl overflow-hidden p-5 animate-in slide-in-from-bottom-5 duration-200">
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center space-x-2">
          <div className="w-7 h-7 rounded-lg bg-indigo-600/20 border border-indigo-500/30 flex items-center justify-center text-cyan-400">
            <Icon className="w-4 h-4" />
          </div>
          <span className="text-[11px] font-bold text-indigo-400 uppercase tracking-wider">
            Tour • Step {currentStep + 1} of {tourSteps.length}
          </span>
        </div>

        <button onClick={onClose} className="text-slate-400 hover:text-white p-1 rounded-md">
          <X className="w-3.5 h-3.5" />
        </button>
      </div>

      <h4 className="text-sm font-bold text-white mb-1.5">{step.title}</h4>
      <p className="text-xs text-slate-300 leading-relaxed mb-4">{step.desc}</p>

      {/* Footer Navigation */}
      <div className="flex items-center justify-between pt-2 border-t border-slate-800/80">
        <button
          onClick={() => setCurrentStep((prev) => Math.max(0, prev - 1))}
          disabled={currentStep === 0}
          className="text-xs text-slate-400 hover:text-white disabled:opacity-30 flex items-center space-x-1"
        >
          <ArrowLeft className="w-3 h-3" />
          <span>Back</span>
        </button>

        <button
          onClick={handleNext}
          className="px-3.5 py-1.5 bg-indigo-600 hover:bg-indigo-500 text-xs font-bold text-white rounded-lg flex items-center space-x-1.5 shadow-md shadow-indigo-600/20 transition-all"
        >
          <span>{currentStep === tourSteps.length - 1 ? 'Finish Tour' : 'Next Step'}</span>
          <ArrowRight className="w-3 h-3" />
        </button>
      </div>
    </div>
  );
};
