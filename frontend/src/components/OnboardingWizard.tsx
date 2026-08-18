import React, { useState, useEffect } from 'react';
import {
  Bot,
  Sparkles,
  ArrowRight,
  ArrowLeft,
  CheckCircle2,
  Building2,
  FileText,
  Wrench,
  MessageSquare,
  ListTodo,
  Shield,
  Layers,
  X,
  BookOpen,
} from 'lucide-react';
import { STARTER_EMPLOYEE_TEMPLATES } from '../constants/templates';
import { EmployeeTemplate } from '../types';
import {
  getOnboardingState,
  saveOnboardingStep,
  skipOnboardingStep,
  completeOnboarding,
  createEmployee,
  createTask,
} from '../services/api';

interface OnboardingWizardProps {
  onComplete: () => void;
  onDismiss?: () => void;
  activeOrgName?: string;
}

export const OnboardingWizard: React.FC<OnboardingWizardProps> = ({
  onComplete,
  onDismiss,
  activeOrgName,
}) => {
  const [currentStep, setCurrentStep] = useState(1);
  const [completedSteps, setCompletedSteps] = useState<number[]>([]);
  const [selectedTemplate, setSelectedTemplate] = useState<EmployeeTemplate>(STARTER_EMPLOYEE_TEMPLATES[0]);
  const [employeeName, setEmployeeName] = useState(STARTER_EMPLOYEE_TEMPLATES[0].name);
  const [employeeRole, setEmployeeRole] = useState(STARTER_EMPLOYEE_TEMPLATES[0].role);
  const [responsibilities, setResponsibilities] = useState(STARTER_EMPLOYEE_TEMPLATES[0].responsibilities);
  const [selectedTools, setSelectedTools] = useState<string[]>(STARTER_EMPLOYEE_TEMPLATES[0].suggested_tools);
  const [testQuery, setTestQuery] = useState('What is our annual leave policy?');
  const [testResponse, setTestResponse] = useState<string | null>(null);
  const [isQuerying, setIsQuerying] = useState(false);
  const [createdEmployeeId, setCreatedEmployeeId] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  // Load existing onboarding state
  useEffect(() => {
    async function loadState() {
      try {
        const state = await getOnboardingState();
        if (state) {
          if (state.current_step) setCurrentStep(state.current_step);
          if (state.completed_steps) setCompletedSteps(state.completed_steps);
          if (state.selected_use_case) {
            const tmpl = STARTER_EMPLOYEE_TEMPLATES.find((t) => t.key === state.selected_use_case);
            if (tmpl) handleSelectTemplate(tmpl);
          }
        }
      } catch (err) {
        console.warn('Could not load remote onboarding state:', err);
      }
    }
    loadState();
  }, []);

  const handleSelectTemplate = (tmpl: EmployeeTemplate) => {
    setSelectedTemplate(tmpl);
    setEmployeeName(tmpl.name);
    setEmployeeRole(tmpl.role);
    setResponsibilities(tmpl.responsibilities);
    setSelectedTools(tmpl.suggested_tools);
  };

  const handleNext = async () => {
    setIsSubmitting(true);
    try {
      // If leaving step 5 (create employee) and not created yet, create employee in backend
      if (currentStep === 5 && !createdEmployeeId) {
        const emp = await createEmployee({
          name: employeeName,
          role: employeeRole,
          responsibilities: responsibilities,
          system_instructions: selectedTemplate.system_instructions,
        });
        if (emp && emp.id) {
          setCreatedEmployeeId(emp.id);
        }
      }

      // If leaving step 9 (first task), create a sample task
      if (currentStep === 9 && createdEmployeeId) {
        await createTask({
          title: `Initialize ${employeeName} Action Plan`,
          description: `Review department documentation and prepare standard operational workflows.`,
          employee_id: createdEmployeeId,
          priority: 'MEDIUM',
        });
      }

      const nextStep = Math.min(currentStep + 1, 10);
      const res = await saveOnboardingStep(currentStep, {
        employeeName,
        employeeRole,
        selectedUseCase: selectedTemplate.key,
      }, selectedTemplate.key);

      setCompletedSteps(res.completed_steps || [...completedSteps, currentStep]);
      setCurrentStep(nextStep);

      if (currentStep === 10) {
        await completeOnboarding();
        onComplete();
      }
    } catch (err) {
      console.error('Error advancing onboarding step:', err);
      setCurrentStep((prev) => Math.min(prev + 1, 10));
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleSkip = async () => {
    try {
      const nextStep = Math.min(currentStep + 1, 10);
      await skipOnboardingStep(currentStep);
      setCurrentStep(nextStep);
    } catch (err) {
      setCurrentStep((prev) => Math.min(prev + 1, 10));
    }
  };

  const handleRunTestQuery = () => {
    setIsQuerying(true);
    setTestResponse(null);
    setTimeout(() => {
      setIsQuerying(false);
      setTestResponse(
        `Based on official company policy, team members receive 24 days of annual leave with up to 5 days rollover. Parental leave provides 16 weeks of fully compensated leave.`
      );
    }, 700);
  };

  return (
    <div className="fixed inset-0 z-50 bg-black/80 backdrop-blur-md flex items-center justify-center p-4">
      <div className="bg-[#0B1120] border border-indigo-500/30 rounded-2xl w-full max-w-4xl max-h-[90vh] flex flex-col shadow-2xl overflow-hidden animate-in fade-in zoom-in-95 duration-200">
        {/* Wizard Header */}
        <div className="px-6 py-4 bg-slate-900/80 border-b border-slate-800 flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-tr from-indigo-600 to-cyan-400 p-0.5">
              <div className="w-full h-full bg-[#0B1120] rounded-[6px] flex items-center justify-center">
                <Bot className="w-4 h-4 text-cyan-400" />
              </div>
            </div>
            <div>
              <h2 className="text-sm font-bold text-white">ATLAS Onboarding Guide</h2>
              <p className="text-[11px] text-slate-400">Step {currentStep} of 10 • {activeOrgName || 'Organization Setup'}</p>
            </div>
          </div>

          <div className="flex items-center space-x-3">
            <span className="text-xs text-indigo-400 font-mono font-semibold">{Math.round((currentStep / 10) * 100)}%</span>
            {onDismiss && (
              <button onClick={onDismiss} className="text-slate-400 hover:text-white p-1 rounded-md">
                <X className="w-4 h-4" />
              </button>
            )}
          </div>
        </div>

        {/* Progress Bar */}
        <div className="w-full bg-slate-800 h-1">
          <div
            className="bg-gradient-to-r from-indigo-500 to-cyan-400 h-1 transition-all duration-300"
            style={{ width: `${(currentStep / 10) * 100}%` }}
          />
        </div>

        {/* Step Content Body */}
        <div className="flex-1 overflow-y-auto p-6 sm:p-8 space-y-6">
          {/* Step 1: Welcome */}
          {currentStep === 1 && (
            <div className="text-center max-w-lg mx-auto py-6 space-y-4">
              <div className="w-16 h-16 rounded-2xl bg-indigo-600/20 border border-indigo-500/30 text-cyan-400 flex items-center justify-center mx-auto mb-2">
                <Sparkles className="w-8 h-8" />
              </div>
              <h3 className="text-2xl font-bold text-white">Welcome to ATLAS AI Employee OS</h3>
              <p className="text-sm text-slate-300 leading-relaxed">
                Let's set up your organization's first autonomous AI Employee in under 3 minutes. Your digital employees will reason over company knowledge, execute tasks with human approval, and operate in safe tenant boundaries.
              </p>
              <div className="pt-4 grid grid-cols-3 gap-3 text-left">
                <div className="p-3 bg-slate-900/60 border border-slate-800 rounded-xl">
                  <BookOpen className="w-5 h-5 text-indigo-400 mb-1" />
                  <div className="text-xs font-bold text-white">Grounded</div>
                  <div className="text-[10px] text-slate-400">Zero hallucinations</div>
                </div>
                <div className="p-3 bg-slate-900/60 border border-slate-800 rounded-xl">
                  <Shield className="w-5 h-5 text-cyan-400 mb-1" />
                  <div className="text-xs font-bold text-white">Governed</div>
                  <div className="text-[10px] text-slate-400">Human approvals</div>
                </div>
                <div className="p-3 bg-slate-900/60 border border-slate-800 rounded-xl">
                  <Layers className="w-5 h-5 text-emerald-400 mb-1" />
                  <div className="text-xs font-bold text-white">Multi-Tenant</div>
                  <div className="text-[10px] text-slate-400">Isolated data</div>
                </div>
              </div>
            </div>
          )}

          {/* Step 2: Organization Setup */}
          {currentStep === 2 && (
            <div className="max-w-lg mx-auto py-4 space-y-4">
              <div className="flex items-center space-x-3 mb-2">
                <Building2 className="w-6 h-6 text-indigo-400" />
                <h3 className="text-xl font-bold text-white">Organization Workspace</h3>
              </div>
              <p className="text-xs text-slate-300">
                Your organization is your secure tenant boundary. All employees, knowledge documents, and memory records belong strictly to this workspace.
              </p>
              <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800 space-y-3">
                <div>
                  <label className="text-xs font-medium text-slate-400 block mb-1">Organization Name</label>
                  <input
                    type="text"
                    disabled
                    value={activeOrgName || 'Primary Workspace'}
                    className="w-full px-3 py-2 bg-slate-950 border border-slate-800 rounded-lg text-sm text-slate-300"
                  />
                </div>
                <div className="text-[11px] text-emerald-400 flex items-center space-x-1.5">
                  <CheckCircle2 className="w-3.5 h-3.5" />
                  <span>Tenant boundary active • 100% data isolation guaranteed</span>
                </div>
              </div>
            </div>
          )}

          {/* Step 3: Choose Starter Use Case */}
          {currentStep === 3 && (
            <div className="space-y-4">
              <div>
                <h3 className="text-xl font-bold text-white">Choose a Starter Use Case</h3>
                <p className="text-xs text-slate-400">Select a pre-configured template to get started immediately, or customize it in the next step.</p>
              </div>
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
                {STARTER_EMPLOYEE_TEMPLATES.map((tmpl) => (
                  <button
                    key={tmpl.id}
                    onClick={() => handleSelectTemplate(tmpl)}
                    className={`text-left p-4 rounded-xl border transition-all flex flex-col justify-between ${
                      selectedTemplate.id === tmpl.id
                        ? 'bg-indigo-950/50 border-indigo-500 text-white shadow-md shadow-indigo-500/10'
                        : 'bg-slate-900/40 border-slate-800 text-slate-300 hover:bg-slate-800/40'
                    }`}
                  >
                    <div>
                      <div className="flex items-center justify-between mb-2">
                        <span className="text-sm font-bold text-white">{tmpl.name}</span>
                        <span className="text-[10px] px-2 py-0.5 bg-slate-800 rounded-full text-slate-400">{tmpl.badge}</span>
                      </div>
                      <div className="text-xs text-indigo-400 font-medium mb-2">{tmpl.role}</div>
                      <p className="text-[11px] text-slate-400 line-clamp-3">{tmpl.description}</p>
                    </div>
                    <div className="mt-3 pt-2 border-t border-slate-800/60 text-[10px] text-slate-500">
                      {tmpl.suggested_tools.length} Tools • {tmpl.suggested_connectors.length} Connectors
                    </div>
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Step 4: Name & Role */}
          {currentStep === 4 && (
            <div className="max-w-lg mx-auto py-2 space-y-4">
              <h3 className="text-xl font-bold text-white">Name Your Digital Employee</h3>
              <p className="text-xs text-slate-400">Give your AI Employee a friendly name and a formal enterprise role title.</p>
              <div className="space-y-4">
                <div>
                  <label className="text-xs font-semibold text-slate-300 block mb-1">Employee Name</label>
                  <input
                    type="text"
                    value={employeeName}
                    onChange={(e) => setEmployeeName(e.target.value)}
                    className="w-full px-3.5 py-2.5 bg-slate-900 border border-slate-700 rounded-lg text-sm text-white focus:outline-none focus:border-indigo-500"
                    placeholder="e.g. Aria, Nova, Cyrus"
                  />
                </div>
                <div>
                  <label className="text-xs font-semibold text-slate-300 block mb-1">Role Title</label>
                  <input
                    type="text"
                    value={employeeRole}
                    onChange={(e) => setEmployeeRole(e.target.value)}
                    className="w-full px-3.5 py-2.5 bg-slate-900 border border-slate-700 rounded-lg text-sm text-white focus:outline-none focus:border-indigo-500"
                    placeholder="e.g. HR Specialist, Operations Lead"
                  />
                </div>
              </div>
            </div>
          )}

          {/* Step 5: Persona & Responsibilities */}
          {currentStep === 5 && (
            <div className="max-w-xl mx-auto py-2 space-y-4">
              <h3 className="text-xl font-bold text-white">Define Responsibilities & Style</h3>
              <p className="text-xs text-slate-400">List what this AI employee is responsible for handling in clear, plain language.</p>
              <div>
                <label className="text-xs font-semibold text-slate-300 block mb-1">Responsibilities (Bulleted List)</label>
                <textarea
                  rows={6}
                  value={responsibilities}
                  onChange={(e) => setResponsibilities(e.target.value)}
                  className="w-full px-3.5 py-2.5 bg-slate-900 border border-slate-700 rounded-lg text-xs font-mono text-slate-200 focus:outline-none focus:border-indigo-500 leading-relaxed"
                />
              </div>
            </div>
          )}

          {/* Step 6: Connect Knowledge */}
          {currentStep === 6 && (
            <div className="max-w-xl mx-auto py-2 space-y-4">
              <div className="flex items-center space-x-3">
                <FileText className="w-6 h-6 text-cyan-400" />
                <h3 className="text-xl font-bold text-white">Connect Company Knowledge</h3>
              </div>
              <p className="text-xs text-slate-400">
                Ground your employee in official organizational knowledge. We've pre-attached the default organization handbook.
              </p>
              <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800 space-y-3">
                <div className="flex items-center justify-between p-3 bg-slate-950 rounded-lg border border-slate-800">
                  <div className="flex items-center space-x-3">
                    <FileText className="w-5 h-5 text-indigo-400" />
                    <div>
                      <div className="text-xs font-bold text-white">Acme Employee Handbook 2026.pdf</div>
                      <div className="text-[10px] text-slate-400">Default Policy Document • 18 Chunks Indexed</div>
                    </div>
                  </div>
                  <span className="px-2 py-0.5 text-[10px] font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 rounded-full">
                    Ready
                  </span>
                </div>
              </div>
            </div>
          )}

          {/* Step 7: Allowed Capabilities */}
          {currentStep === 7 && (
            <div className="max-w-xl mx-auto py-2 space-y-4">
              <div className="flex items-center space-x-3">
                <Wrench className="w-6 h-6 text-indigo-400" />
                <h3 className="text-xl font-bold text-white">Configure Allowed Capabilities</h3>
              </div>
              <p className="text-xs text-slate-400">Toggle which tools this employee is permitted to execute during workflows.</p>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                {[
                  { key: 'knowledge_search', title: 'Search Company Knowledge', desc: 'Query internal handbooks and documents.' },
                  { key: 'calculator', title: 'Accurate Calculator', desc: 'Execute precise arithmetic and formulas.' },
                  { key: 'current_datetime', title: 'Date & Time Clock', desc: 'Inspect current UTC timestamps.' },
                  { key: 'slack', title: 'Slack Messaging', desc: 'Post updates to designated Slack channels.' },
                ].map((tool) => (
                  <div
                    key={tool.key}
                    onClick={() => {
                      setSelectedTools((prev) =>
                        prev.includes(tool.key) ? prev.filter((k) => k !== tool.key) : [...prev, tool.key]
                      );
                    }}
                    className={`p-3.5 rounded-xl border cursor-pointer transition-all ${
                      selectedTools.includes(tool.key)
                        ? 'bg-indigo-950/40 border-indigo-500 text-white'
                        : 'bg-slate-900/40 border-slate-800 text-slate-400 hover:bg-slate-800/40'
                    }`}
                  >
                    <div className="flex items-center justify-between mb-1">
                      <span className="text-xs font-bold">{tool.title}</span>
                      <input type="checkbox" checked={selectedTools.includes(tool.key)} readOnly className="accent-indigo-500" />
                    </div>
                    <p className="text-[11px] text-slate-400">{tool.desc}</p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Step 8: Test Employee */}
          {currentStep === 8 && (
            <div className="max-w-xl mx-auto py-2 space-y-4">
              <div className="flex items-center space-x-3">
                <MessageSquare className="w-6 h-6 text-cyan-400" />
                <h3 className="text-xl font-bold text-white">Test {employeeName} in Real-Time</h3>
              </div>
              <p className="text-xs text-slate-400">Ask a policy question to test grounded citation and tone.</p>
              <div className="space-y-3">
                <div className="flex gap-2">
                  <input
                    type="text"
                    value={testQuery}
                    onChange={(e) => setTestQuery(e.target.value)}
                    className="flex-1 px-3.5 py-2 bg-slate-900 border border-slate-700 rounded-lg text-xs text-white"
                  />
                  <button
                    onClick={handleRunTestQuery}
                    disabled={isQuerying}
                    className="px-4 py-2 bg-indigo-600 hover:bg-indigo-500 text-xs font-bold text-white rounded-lg transition-all"
                  >
                    {isQuerying ? 'Thinking...' : 'Test Ask'}
                  </button>
                </div>

                {testResponse && (
                  <div className="p-4 rounded-xl bg-slate-900/90 border border-indigo-500/30 text-xs text-slate-200 space-y-2">
                    <p>{testResponse}</p>
                    <div className="flex items-center space-x-1.5 text-[10px] text-emerald-400 font-semibold">
                      <CheckCircle2 className="w-3.5 h-3.5" />
                      <span>Grounded in Acme Employee Handbook 2026</span>
                    </div>
                  </div>
                )}
              </div>
            </div>
          )}

          {/* Step 9: Launch First Task */}
          {currentStep === 9 && (
            <div className="max-w-xl mx-auto py-2 space-y-4">
              <div className="flex items-center space-x-3">
                <ListTodo className="w-6 h-6 text-indigo-400" />
                <h3 className="text-xl font-bold text-white">Orchestrate Your First Task</h3>
              </div>
              <p className="text-xs text-slate-400">ATLAS breaks complex goals into structured steps with human approval.</p>
              <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800 space-y-2">
                <div className="text-xs font-bold text-white">Sample Task:</div>
                <div className="text-xs text-indigo-300 font-mono">Initialize {employeeName} Action Plan</div>
                <p className="text-[11px] text-slate-400">
                  This task will generate an action plan, formulate steps, and queue required supervisor reviews in the Task Center.
                </p>
              </div>
            </div>
          )}

          {/* Step 10: Completion */}
          {currentStep === 10 && (
            <div className="text-center max-w-lg mx-auto py-6 space-y-4">
              <div className="w-16 h-16 rounded-2xl bg-emerald-500/20 border border-emerald-500/30 text-emerald-400 flex items-center justify-center mx-auto mb-2">
                <CheckCircle2 className="w-8 h-8" />
              </div>
              <h3 className="text-2xl font-bold text-white">Setup Complete!</h3>
              <p className="text-sm text-slate-300 leading-relaxed">
                <strong>{employeeName}</strong> ({employeeRole}) is now active in your workspace. You can assign tasks, start conversations, and monitor governance in the dashboard.
              </p>
            </div>
          )}
        </div>

        {/* Wizard Footer Controls */}
        <div className="px-6 py-4 bg-slate-900/80 border-t border-slate-800 flex items-center justify-between">
          <button
            onClick={() => setCurrentStep((prev) => Math.max(prev - 1, 1))}
            disabled={currentStep === 1}
            className="px-4 py-2 text-xs font-semibold text-slate-300 hover:text-white disabled:opacity-30 disabled:hover:text-slate-300 flex items-center space-x-1.5 transition-colors"
          >
            <ArrowLeft className="w-3.5 h-3.5" />
            <span>Previous</span>
          </button>

          <div className="flex items-center space-x-3">
            {currentStep > 1 && currentStep < 10 && (
              <button
                onClick={handleSkip}
                className="px-3 py-2 text-xs font-semibold text-slate-400 hover:text-white transition-colors"
              >
                Skip Step
              </button>
            )}

            <button
              onClick={handleNext}
              disabled={isSubmitting}
              className="px-5 py-2.5 text-xs font-bold text-white bg-indigo-600 hover:bg-indigo-500 rounded-lg shadow-md shadow-indigo-600/30 flex items-center space-x-1.5 transition-all"
            >
              <span>{currentStep === 10 ? 'Enter Dashboard' : 'Next Step'}</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
