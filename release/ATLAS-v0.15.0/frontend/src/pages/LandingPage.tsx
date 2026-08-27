import React, { useState, useEffect, useRef } from 'react';
import {
  Bot,
  Sparkles,
  Shield,
  Database,
  ArrowRight,
  CheckCircle2,
  Lock,
  Play,
  ChevronRight,
} from 'lucide-react';
import { STARTER_EMPLOYEE_TEMPLATES } from '../constants/templates';
import { PrivacyPolicyModal } from '../components/legal/PrivacyPolicyModal';
import { TermsOfServiceModal } from '../components/legal/TermsOfServiceModal';
import { AcceptableUsePolicyModal } from '../components/legal/AcceptableUsePolicyModal';
import { SecurityOverviewModal } from '../components/legal/SecurityOverviewModal';

interface LandingPageProps {
  onGetStarted: () => void;
  onExploreDemo: () => void;
  onLogin: () => void;
}

export const LandingPage: React.FC<LandingPageProps> = ({
  onGetStarted,
  onExploreDemo,
  onLogin,
}) => {
  const [selectedTemplateIndex, setSelectedTemplateIndex] = useState(0);
  const [demoQuery, setDemoQuery] = useState('What is our annual leave policy?');
  const [demoAnswer, setDemoAnswer] = useState<string | null>(null);
  const [isAnswering, setIsAnswering] = useState(false);
  const [activeLegalModal, setActiveLegalModal] = useState<'privacy' | 'terms' | 'aup' | 'security' | null>(null);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);

  // 3D-like Particle Canvas Animation (respects prefers-reduced-motion)
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const mediaQuery = window.matchMedia('(prefers-reduced-motion: reduce)');
    if (mediaQuery.matches) return;

    let animationFrameId: number;
    let width = (canvas.width = canvas.parentElement?.clientWidth || window.innerWidth);
    let height = (canvas.height = canvas.parentElement?.clientHeight || 600);

    const particles: Array<{
      x: number;
      y: number;
      vx: number;
      vy: number;
      radius: number;
      color: string;
    }> = [];

    const colors = ['rgba(99, 102, 241, 0.4)', 'rgba(56, 189, 248, 0.3)', 'rgba(168, 85, 247, 0.35)'];

    for (let i = 0; i < 45; i++) {
      particles.push({
        x: Math.random() * width,
        y: Math.random() * height,
        vx: (Math.random() - 0.5) * 0.6,
        vy: (Math.random() - 0.5) * 0.6,
        radius: Math.random() * 2 + 1,
        color: colors[Math.floor(Math.random() * colors.length)],
      });
    }

    const render = () => {
      ctx.clearRect(0, 0, width, height);

      // Draw connecting lines
      for (let i = 0; i < particles.length; i++) {
        for (let j = i + 1; j < particles.length; j++) {
          const dx = particles[i].x - particles[j].x;
          const dy = particles[i].y - particles[j].y;
          const dist = Math.sqrt(dx * dx + dy * dy);

          if (dist < 110) {
            ctx.beginPath();
            ctx.moveTo(particles[i].x, particles[i].y);
            ctx.lineTo(particles[j].x, particles[j].y);
            ctx.strokeStyle = `rgba(99, 102, 241, ${0.15 * (1 - dist / 110)})`;
            ctx.lineWidth = 0.6;
            ctx.stroke();
          }
        }
      }

      // Draw and move particles
      for (const p of particles) {
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
        ctx.fillStyle = p.color;
        ctx.fill();

        p.x += p.vx;
        p.y += p.vy;

        if (p.x < 0 || p.x > width) p.vx *= -1;
        if (p.y < 0 || p.y > height) p.vy *= -1;
      }

      animationFrameId = requestAnimationFrame(render);
    };

    render();

    const handleResize = () => {
      if (canvas && canvas.parentElement) {
        width = canvas.width = canvas.parentElement.clientWidth;
        height = canvas.height = canvas.parentElement.clientHeight;
      }
    };

    window.addEventListener('resize', handleResize);

    return () => {
      cancelAnimationFrame(animationFrameId);
      window.removeEventListener('resize', handleResize);
    };
  }, []);

  const handleRunDemoQuery = () => {
    setIsAnswering(true);
    setDemoAnswer(null);
    setTimeout(() => {
      setIsAnswering(false);
      setDemoAnswer(
        'According to **Section 4.2 of the Acme Employee Handbook 2026**, full-time team members accrue **24 days** of paid time off per calendar year. Up to **5 unused days** automatically roll over into the following year.'
      );
    }, 600);
  };

  const currentTemplate = STARTER_EMPLOYEE_TEMPLATES[selectedTemplateIndex] || STARTER_EMPLOYEE_TEMPLATES[0];

  return (
    <div className="min-h-screen bg-[#090D16] text-[#E2E8F0] font-sans antialiased overflow-x-hidden">
      {/* Top Marketing Navigation */}
      <header className="sticky top-0 z-50 backdrop-blur-xl bg-[#090D16]/80 border-b border-indigo-900/30">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-indigo-600 via-blue-500 to-cyan-400 p-0.5 shadow-lg shadow-indigo-500/20">
              <div className="w-full h-full bg-[#0B1120] rounded-[10px] flex items-center justify-center">
                <Bot className="w-5 h-5 text-cyan-400" />
              </div>
            </div>
            <div>
              <div className="flex items-center space-x-2">
                <span className="text-xl font-bold tracking-tight bg-gradient-to-r from-white via-indigo-100 to-indigo-300 bg-clip-text text-transparent">
                  ATLAS
                </span>
                <span className="px-2 py-0.5 text-[10px] font-semibold bg-indigo-500/10 text-indigo-400 border border-indigo-500/20 rounded-full">
                  v0.15.0
                </span>
              </div>
              <span className="text-[11px] text-slate-400 hidden sm:inline">AI Employee Operating System</span>
            </div>
          </div>

          <nav className="hidden md:flex items-center space-x-8 text-sm font-medium text-slate-300">
            <a href="#how-it-works" className="hover:text-cyan-400 transition-colors">How It Works</a>
            <a href="#templates" className="hover:text-cyan-400 transition-colors">AI Roles</a>
            <a href="#capabilities" className="hover:text-cyan-400 transition-colors">Capabilities</a>
            <a href="#security" className="hover:text-cyan-400 transition-colors">Security & Governance</a>
            <a href="#preview" className="hover:text-cyan-400 transition-colors">Product Preview</a>
          </nav>

          <div className="flex items-center space-x-3">
            <button
              onClick={onExploreDemo}
              className="px-3.5 py-1.5 text-xs font-semibold text-cyan-300 bg-cyan-500/10 hover:bg-cyan-500/20 border border-cyan-500/30 rounded-lg transition-all"
            >
              Demo Mode
            </button>
            <button
              onClick={onLogin}
              className="px-3.5 py-1.5 text-xs font-semibold text-slate-300 hover:text-white transition-colors"
            >
              Sign In
            </button>
            <button
              onClick={onGetStarted}
              className="px-4 py-2 text-xs font-semibold text-white bg-gradient-to-r from-indigo-600 to-blue-600 hover:from-indigo-500 hover:to-blue-500 rounded-lg shadow-md shadow-indigo-600/30 transition-all flex items-center space-x-1.5"
            >
              <span>Build AI Employee</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </button>
          </div>
        </div>
      </header>

      {/* Hero Section with Canvas Particles */}
      <section className="relative pt-20 pb-28 overflow-hidden">
        <canvas
          ref={canvasRef}
          className="absolute inset-0 w-full h-full pointer-events-none opacity-60"
        />

        <div className="absolute top-1/4 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[350px] bg-gradient-to-tr from-indigo-600/20 via-blue-600/15 to-transparent blur-[120px] rounded-full pointer-events-none" />

        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 relative z-10 text-center">
          <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-indigo-950/60 border border-indigo-500/30 text-xs text-indigo-300 mb-6 backdrop-blur-md">
            <Sparkles className="w-3.5 h-3.5 text-cyan-400 animate-pulse" />
            <span>Next-Generation Autonomous AI Employees for Enterprise Teams</span>
          </div>

          <h1 className="text-4xl sm:text-5xl lg:text-6xl font-extrabold tracking-tight text-white max-w-4xl mx-auto leading-tight sm:leading-none">
            Deploy Governed AI Employees Grounded in{' '}
            <span className="bg-gradient-to-r from-cyan-400 via-blue-400 to-indigo-300 bg-clip-text text-transparent">
              Company Knowledge
            </span>
          </h1>

          <p className="mt-6 text-lg sm:text-xl text-slate-300 max-w-3xl mx-auto leading-relaxed">
            ATLAS provides specialized digital employees that reason over company documents, execute governed tool workflows with human approval gates, operate in strict multi-tenant boundaries, and connect securely to business apps.
          </p>

          <div className="mt-10 flex flex-wrap items-center justify-center gap-4">
            <button
              onClick={onGetStarted}
              className="px-7 py-3.5 text-sm font-bold text-white bg-gradient-to-r from-indigo-600 via-blue-600 to-cyan-500 hover:opacity-95 rounded-xl shadow-xl shadow-indigo-600/30 transition-all flex items-center space-x-2.5 group"
            >
              <span>Build Your First AI Employee</span>
              <ArrowRight className="w-4 h-4 group-hover:translate-x-0.5 transition-transform" />
            </button>

            <button
              onClick={onExploreDemo}
              className="px-6 py-3.5 text-sm font-semibold text-slate-200 bg-slate-800/80 hover:bg-slate-700/80 border border-slate-700 rounded-xl backdrop-blur-md transition-all flex items-center space-x-2"
            >
              <Play className="w-4 h-4 text-cyan-400" />
              <span>Explore Synthetic Demo Mode</span>
            </button>
          </div>

          {/* Social Proof & Metrics Badges */}
          <div className="mt-14 pt-8 border-t border-slate-800/80 grid grid-cols-2 sm:grid-cols-4 gap-6 text-center">
            <div className="p-3 bg-slate-900/40 rounded-xl border border-slate-800/60">
              <div className="text-2xl font-bold text-white tracking-tight">100%</div>
              <div className="text-xs text-slate-400 mt-0.5">Tenant Isolation & IDOR Defense</div>
            </div>
            <div className="p-3 bg-slate-900/40 rounded-xl border border-slate-800/60">
              <div className="text-2xl font-bold text-cyan-400 tracking-tight">AES-128</div>
              <div className="text-xs text-slate-400 mt-0.5">Encrypted Connector Secrets</div>
            </div>
            <div className="p-3 bg-slate-900/40 rounded-xl border border-slate-800/60">
              <div className="text-2xl font-bold text-indigo-400 tracking-tight">Governed</div>
              <div className="text-xs text-slate-400 mt-0.5">Human Approval Workflows</div>
            </div>
            <div className="p-3 bg-slate-900/40 rounded-xl border border-slate-800/60">
              <div className="text-2xl font-bold text-emerald-400 tracking-tight">Zero-Secret</div>
              <div className="text-xs text-slate-400 mt-0.5">Clean Data Portability Export</div>
            </div>
          </div>
        </div>
      </section>

      {/* Problem vs ATLAS Solution */}
      <section className="py-20 bg-slate-950/60 border-y border-slate-800/60 relative">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-3xl mx-auto mb-16">
            <h2 className="text-3xl font-bold text-white">Why Modern Enterprise Teams Choose ATLAS</h2>
            <p className="mt-3 text-slate-400">Moving beyond raw conversational chatbots to governed, structured digital coworkers.</p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            <div className="p-8 rounded-2xl bg-red-950/10 border border-red-900/20">
              <div className="text-sm font-bold text-red-400 uppercase tracking-wider mb-4 flex items-center space-x-2">
                <span>Generic Chatbots & Unstructured AI</span>
              </div>
              <ul className="space-y-4 text-sm text-slate-300">
                <li className="flex items-start space-x-3">
                  <span className="text-red-400 font-bold">✕</span>
                  <span>Ungrounded responses with hallucinated policies and unverifiable sources.</span>
                </li>
                <li className="flex items-start space-x-3">
                  <span className="text-red-400 font-bold">✕</span>
                  <span>Unrestricted tool access risking unreviewed mutations to external databases.</span>
                </li>
                <li className="flex items-start space-x-3">
                  <span className="text-red-400 font-bold">✕</span>
                  <span>Zero multi-tenant boundaries leading to cross-organization information leakage.</span>
                </li>
                <li className="flex items-start space-x-3">
                  <span className="text-red-400 font-bold">✕</span>
                  <span>Opaque execution logs lacking auditable step-by-step verification.</span>
                </li>
              </ul>
            </div>

            <div className="p-8 rounded-2xl bg-indigo-950/20 border border-indigo-500/30 relative">
              <div className="absolute top-4 right-4 px-2.5 py-1 text-[11px] font-bold text-cyan-300 bg-cyan-950/60 border border-cyan-500/30 rounded-full">
                ATLAS Standard
              </div>
              <div className="text-sm font-bold text-cyan-400 uppercase tracking-wider mb-4 flex items-center space-x-2">
                <span>The ATLAS AI Employee OS</span>
              </div>
              <ul className="space-y-4 text-sm text-slate-200">
                <li className="flex items-start space-x-3">
                  <CheckCircle2 className="w-5 h-5 text-cyan-400 shrink-0" />
                  <span><strong>Grounded in Official Knowledge:</strong> Every response is checked against company documents with direct source citations.</span>
                </li>
                <li className="flex items-start space-x-3">
                  <CheckCircle2 className="w-5 h-5 text-cyan-400 shrink-0" />
                  <span><strong>Governed Task Execution:</strong> High-risk tool calls require mandatory human manager approvals before running.</span>
                </li>
                <li className="flex items-start space-x-3">
                  <CheckCircle2 className="w-5 h-5 text-cyan-400 shrink-0" />
                  <span><strong>Deterministic Safety Guardrails:</strong> Active prompt injection filtering, sensitive credential scrubbing, and rate limits.</span>
                </li>
                <li className="flex items-start space-x-3">
                  <CheckCircle2 className="w-5 h-5 text-cyan-400 shrink-0" />
                  <span><strong>Encrypted & Isolated:</strong> Organization-scoped tenant boundaries with AES-encrypted connector credentials at rest.</span>
                </li>
              </ul>
            </div>
          </div>
        </div>
      </section>

      {/* How ATLAS Works: 4-Step Pipeline */}
      <section id="how-it-works" className="py-24 relative">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-3xl mx-auto mb-16">
            <span className="text-xs font-bold text-indigo-400 uppercase tracking-wider">Operational Architecture</span>
            <h2 className="text-3xl font-bold text-white mt-2">How ATLAS Powers Governed AI Work</h2>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
            <div className="p-6 rounded-2xl bg-[#0F172A]/70 border border-slate-800/80 relative group hover:border-indigo-500/40 transition-all">
              <div className="w-12 h-12 rounded-xl bg-indigo-600/10 border border-indigo-500/20 text-indigo-400 flex items-center justify-center mb-5 font-mono font-bold text-lg">
                01
              </div>
              <h3 className="text-lg font-bold text-white mb-2">Connect Knowledge</h3>
              <p className="text-xs text-slate-400 leading-relaxed">
                Upload organizational policies, SOPs, and handbooks. Documents are indexed and isolated by tenant.
              </p>
            </div>

            <div className="p-6 rounded-2xl bg-[#0F172A]/70 border border-slate-800/80 relative group hover:border-indigo-500/40 transition-all">
              <div className="w-12 h-12 rounded-xl bg-blue-600/10 border border-blue-500/20 text-blue-400 flex items-center justify-center mb-5 font-mono font-bold text-lg">
                02
              </div>
              <h3 className="text-lg font-bold text-white mb-2">Define AI Employee</h3>
              <p className="text-xs text-slate-400 leading-relaxed">
                Choose a pre-built role template or define custom responsibilities, working style, and tool permissions.
              </p>
            </div>

            <div className="p-6 rounded-2xl bg-[#0F172A]/70 border border-slate-800/80 relative group hover:border-indigo-500/40 transition-all">
              <div className="w-12 h-12 rounded-xl bg-cyan-600/10 border border-cyan-500/20 text-cyan-400 flex items-center justify-center mb-5 font-mono font-bold text-lg">
                03
              </div>
              <h3 className="text-lg font-bold text-white mb-2">Orchestrate Tasks</h3>
              <p className="text-xs text-slate-400 leading-relaxed">
                Employees formulate structured multi-step plans. High-risk actions pause for human manager sign-off.
              </p>
            </div>

            <div className="p-6 rounded-2xl bg-[#0F172A]/70 border border-slate-800/80 relative group hover:border-indigo-500/40 transition-all">
              <div className="w-12 h-12 rounded-xl bg-emerald-600/10 border border-emerald-500/20 text-emerald-400 flex items-center justify-center mb-5 font-mono font-bold text-lg">
                04
              </div>
              <h3 className="text-lg font-bold text-white mb-2">Measure & Govern</h3>
              <p className="text-xs text-slate-400 leading-relaxed">
                Track effectiveness metrics, security posture score, safety review queues, and customer data retention.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* AI Employee Starter Roles Showcase */}
      <section id="templates" className="py-20 bg-slate-950/60 border-y border-slate-800/60">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-3xl mx-auto mb-14">
            <span className="text-xs font-bold text-cyan-400 uppercase tracking-wider">Starter AI Roles</span>
            <h2 className="text-3xl font-bold text-white mt-2">Ready-to-Deploy Employee Templates</h2>
            <p className="mt-3 text-slate-400 text-sm">Choose a starter configuration or customize your own digital employee in seconds.</p>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 items-start">
            {/* Template Selector List */}
            <div className="space-y-3">
              {STARTER_EMPLOYEE_TEMPLATES.map((tmpl, idx) => (
                <button
                  key={tmpl.id}
                  onClick={() => setSelectedTemplateIndex(idx)}
                  className={`w-full text-left p-4 rounded-xl border transition-all flex items-center justify-between ${
                    selectedTemplateIndex === idx
                      ? 'bg-indigo-950/40 border-indigo-500/50 text-white shadow-lg shadow-indigo-500/10'
                      : 'bg-slate-900/40 border-slate-800/80 text-slate-300 hover:bg-slate-800/40 hover:text-white'
                  }`}
                >
                  <div className="flex items-center space-x-3">
                    <div className="w-8 h-8 rounded-lg bg-indigo-500/10 border border-indigo-500/20 flex items-center justify-center text-cyan-400 font-bold text-xs">
                      {tmpl.name[0]}
                    </div>
                    <div>
                      <div className="font-semibold text-sm">{tmpl.name}</div>
                      <div className="text-xs text-slate-400">{tmpl.role}</div>
                    </div>
                  </div>
                  <span className="text-[10px] px-2 py-0.5 rounded-full font-medium bg-slate-800 border border-slate-700 text-slate-300">
                    {tmpl.badge}
                  </span>
                </button>
              ))}
            </div>

            {/* Template Detail Card */}
            <div className="lg:col-span-2 p-6 sm:p-8 rounded-2xl bg-[#0F172A] border border-indigo-500/30 shadow-xl">
              <div className="flex flex-wrap items-center justify-between gap-3 mb-6 pb-6 border-b border-slate-800">
                <div className="flex items-center space-x-3">
                  <div className="w-12 h-12 rounded-xl bg-gradient-to-tr from-indigo-600 to-cyan-400 p-0.5">
                    <div className="w-full h-full bg-[#0B1120] rounded-[10px] flex items-center justify-center">
                      <Bot className="w-6 h-6 text-cyan-400" />
                    </div>
                  </div>
                  <div>
                    <h3 className="text-xl font-bold text-white">{currentTemplate.name}</h3>
                    <p className="text-xs text-indigo-300 font-medium">{currentTemplate.role} • {currentTemplate.category}</p>
                  </div>
                </div>

                <button
                  onClick={onGetStarted}
                  className="px-4 py-2 text-xs font-bold text-white bg-indigo-600 hover:bg-indigo-500 rounded-lg transition-all flex items-center space-x-1.5"
                >
                  <span>Deploy {currentTemplate.name}</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </button>
              </div>

              <div className="space-y-6">
                <div>
                  <h4 className="text-xs font-bold text-slate-400 uppercase tracking-wider mb-2">Role Overview</h4>
                  <p className="text-sm text-slate-300 leading-relaxed">{currentTemplate.description}</p>
                </div>

                <div>
                  <h4 className="text-xs font-bold text-slate-400 uppercase tracking-wider mb-2">Core Responsibilities</h4>
                  <div className="p-3.5 rounded-xl bg-slate-900/80 border border-slate-800 text-xs text-slate-300 font-mono whitespace-pre-line leading-relaxed">
                    {currentTemplate.responsibilities}
                  </div>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div>
                    <h4 className="text-xs font-bold text-slate-400 uppercase tracking-wider mb-2">Allowed Tools</h4>
                    <div className="flex flex-wrap gap-2">
                      {currentTemplate.suggested_tools.map((tool: string) => (
                        <span key={tool} className="px-2.5 py-1 text-xs rounded-md bg-indigo-500/10 border border-indigo-500/20 text-indigo-300 font-mono">
                          {tool}
                        </span>
                      ))}
                    </div>
                  </div>

                  <div>
                    <h4 className="text-xs font-bold text-slate-400 uppercase tracking-wider mb-2">Connectors</h4>
                    <div className="flex flex-wrap gap-2">
                      {currentTemplate.suggested_connectors.map((conn: string) => (
                        <span key={conn} className="px-2.5 py-1 text-xs rounded-md bg-cyan-500/10 border border-cyan-500/20 text-cyan-300 font-mono">
                          {conn}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>

                <div>
                  <h4 className="text-xs font-bold text-slate-400 uppercase tracking-wider mb-2">Starter Questions</h4>
                  <div className="space-y-2">
                    {currentTemplate.starter_prompts.map((prompt: string, i: number) => (
                      <div key={i} className="px-3 py-2 rounded-lg bg-slate-900/60 border border-slate-800 text-xs text-slate-300 flex items-center justify-between">
                        <span>"{prompt}"</span>
                        <ChevronRight className="w-3.5 h-3.5 text-slate-500 shrink-0" />
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Interactive Live Query Preview */}
      <section id="preview" className="py-24 relative">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-12">
            <span className="text-xs font-bold text-indigo-400 uppercase tracking-wider">Live Interaction Demo</span>
            <h2 className="text-3xl font-bold text-white mt-2">Test Grounded Policy Reasoning</h2>
            <p className="mt-2 text-slate-400 text-sm">Experience how an ATLAS HR Specialist cites official handbook sections without hallucinating.</p>
          </div>

          <div className="rounded-2xl bg-[#0F172A] border border-slate-800 shadow-2xl overflow-hidden">
            <div className="px-6 py-4 bg-slate-900/80 border-b border-slate-800 flex items-center justify-between">
              <div className="flex items-center space-x-2">
                <div className="w-3 h-3 rounded-full bg-red-500/80" />
                <div className="w-3 h-3 rounded-full bg-yellow-500/80" />
                <div className="w-3 h-3 rounded-full bg-green-500/80" />
                <span className="text-xs text-slate-400 font-mono ml-2">Aria (HR Specialist) • Acme Employee Handbook 2026</span>
              </div>
              <span className="text-[11px] font-semibold text-cyan-400 bg-cyan-950/60 border border-cyan-500/30 px-2.5 py-0.5 rounded-full">
                Grounded Mode Active
              </span>
            </div>

            <div className="p-6 space-y-5">
              <div className="flex items-start space-x-3">
                <div className="w-8 h-8 rounded-lg bg-slate-800 border border-slate-700 flex items-center justify-center text-xs font-bold text-slate-300 shrink-0">
                  You
                </div>
                <div className="flex-1">
                  <div className="flex gap-2">
                    <input
                      type="text"
                      value={demoQuery}
                      onChange={(e) => setDemoQuery(e.target.value)}
                      className="flex-1 px-4 py-2 text-sm bg-slate-900 border border-slate-700 rounded-lg text-white focus:outline-none focus:border-indigo-500"
                      placeholder="Ask a policy question..."
                    />
                    <button
                      onClick={handleRunDemoQuery}
                      disabled={isAnswering}
                      className="px-4 py-2 text-xs font-bold text-white bg-indigo-600 hover:bg-indigo-500 rounded-lg disabled:opacity-50 transition-all flex items-center space-x-1.5"
                    >
                      <span>Ask Aria</span>
                      <ArrowRight className="w-3.5 h-3.5" />
                    </button>
                  </div>
                </div>
              </div>

              {isAnswering && (
                <div className="flex items-center space-x-3 text-xs text-indigo-400 animate-pulse pl-11">
                  <Sparkles className="w-4 h-4" />
                  <span>Searching Acme Employee Handbook 2026 and synthesizing grounded answer...</span>
                </div>
              )}

              {demoAnswer && (
                <div className="flex items-start space-x-3 pl-0 pt-2 border-t border-slate-800/80">
                  <div className="w-8 h-8 rounded-lg bg-gradient-to-tr from-indigo-600 to-cyan-400 p-0.5 shrink-0">
                    <div className="w-full h-full bg-[#0B1120] rounded-[6px] flex items-center justify-center">
                      <Bot className="w-4 h-4 text-cyan-400" />
                    </div>
                  </div>
                  <div className="flex-1 space-y-2">
                    <div className="p-4 rounded-xl bg-slate-900/90 border border-indigo-500/20 text-sm text-slate-200 leading-relaxed">
                      {demoAnswer}
                    </div>
                    <div className="flex items-center space-x-2 text-[11px] text-slate-400">
                      <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
                      <span>Source Attribution: <strong>Acme Employee Handbook 2026 (Section 4.2)</strong></span>
                    </div>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      </section>

      {/* Enterprise Security & Privacy Focus */}
      <section id="security" className="py-20 bg-slate-950/80 border-t border-slate-800/60">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-3xl mx-auto mb-16">
            <span className="text-xs font-bold text-emerald-400 uppercase tracking-wider">Enterprise Security</span>
            <h2 className="text-3xl font-bold text-white mt-2">Built for Trust, Privacy & Audit Readiness</h2>
            <p className="mt-3 text-slate-400 text-sm">
              ATLAS is engineered with zero-compromise security controls and deterministic governance without false marketing certifications.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="p-6 rounded-2xl bg-[#0F172A]/70 border border-slate-800/80">
              <Shield className="w-8 h-8 text-indigo-400 mb-4" />
              <h3 className="text-base font-bold text-white mb-2">Technical Posture Score</h3>
              <p className="text-xs text-slate-400 leading-relaxed">
                Deterministic 0–100 technical security posture calculation evaluating 50 pre-seeded software controls across identity, encryption, and auditability.
              </p>
            </div>

            <div className="p-6 rounded-2xl bg-[#0F172A]/70 border border-slate-800/80">
              <Lock className="w-8 h-8 text-cyan-400 mb-4" />
              <h3 className="text-base font-bold text-white mb-2">Key Management & Rotation</h3>
              <p className="text-xs text-slate-400 leading-relaxed">
                Multi-version AES symmetric encryption with fallback decryption keys and zero-downtime rotation for stored third-party connector tokens.
              </p>
            </div>

            <div className="p-6 rounded-2xl bg-[#0F172A]/70 border border-slate-800/80">
              <Database className="w-8 h-8 text-emerald-400 mb-4" />
              <h3 className="text-base font-bold text-white mb-2">Customer Data Portability</h3>
              <p className="text-xs text-slate-400 leading-relaxed">
                One-click complete JSON export of tenant assets with SHA-256 integrity digests, strictly omitting password hashes and credential secrets.
              </p>
            </div>
          </div>

          <div className="mt-8 p-4 rounded-xl bg-slate-900/60 border border-slate-800 text-center text-xs text-slate-400">
            <strong>Compliance Disclaimer Notice:</strong> ATLAS provides software safeguards and technical control readiness. ATLAS does not claim formal third-party legal accreditation (e.g. SOC 2 or ISO/IEC 27001). Formal compliance requires operational audits beyond technical code.
          </div>
        </div>
      </section>

      {/* Final Call to Action */}
      <section className="py-24 relative overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-b from-indigo-950/20 to-cyan-950/10 pointer-events-none" />

        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center relative z-10">
          <h2 className="text-3xl sm:text-4xl font-extrabold text-white tracking-tight">
            Ready to Build Your Organization's First AI Employee?
          </h2>
          <p className="mt-4 text-base text-slate-300 max-w-2xl mx-auto">
            Get started in under 3 minutes with pre-built role templates and grounded company knowledge.
          </p>

          <div className="mt-8 flex flex-wrap items-center justify-center gap-4">
            <button
              onClick={onGetStarted}
              className="px-8 py-4 text-sm font-bold text-white bg-gradient-to-r from-indigo-600 via-blue-600 to-cyan-500 hover:opacity-95 rounded-xl shadow-xl shadow-indigo-600/30 transition-all flex items-center space-x-2 group"
            >
              <span>Build Your First AI Employee</span>
              <ArrowRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
            </button>

            <button
              onClick={onExploreDemo}
              className="px-7 py-4 text-sm font-semibold text-slate-200 bg-slate-900/80 hover:bg-slate-800/80 border border-slate-700 rounded-xl transition-all"
            >
              Explore Demo Mode
            </button>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="py-12 border-t border-slate-800/80 bg-[#070A12] text-xs text-slate-400">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-6">
          <div className="flex flex-col sm:flex-row items-center justify-between gap-4">
            <div className="flex items-center space-x-2">
              <Bot className="w-4 h-4 text-cyan-400" />
              <span className="font-bold text-white">ATLAS AI Employee Operating System</span>
              <span className="text-slate-500">•</span>
              <span className="text-emerald-400 font-semibold">Version 1.0.0</span>
            </div>

            <div className="flex items-center space-x-6">
              <button onClick={onExploreDemo} className="hover:text-cyan-400 transition-colors">Demo Mode</button>
              <button onClick={onLogin} className="hover:text-cyan-400 transition-colors">Sign In</button>
              <button onClick={onGetStarted} className="hover:text-cyan-400 transition-colors">Get Started</button>
            </div>
          </div>

          <div className="pt-4 border-t border-slate-900 flex flex-wrap items-center justify-between gap-3 text-[11px] text-slate-500">
            <p>© 2026 ATLAS AI Employee OS. All rights reserved.</p>
            <div className="flex flex-wrap items-center gap-4">
              <button onClick={() => setActiveLegalModal('privacy')} className="hover:text-slate-300 transition-colors">Privacy Policy</button>
              <button onClick={() => setActiveLegalModal('terms')} className="hover:text-slate-300 transition-colors">Terms of Service</button>
              <button onClick={() => setActiveLegalModal('aup')} className="hover:text-slate-300 transition-colors">Acceptable Use</button>
              <button onClick={() => setActiveLegalModal('security')} className="hover:text-slate-300 transition-colors">Security Overview</button>
            </div>
          </div>
        </div>
      </footer>

      {/* Legal & Policy Modals */}
      <PrivacyPolicyModal isOpen={activeLegalModal === 'privacy'} onClose={() => setActiveLegalModal(null)} />
      <TermsOfServiceModal isOpen={activeLegalModal === 'terms'} onClose={() => setActiveLegalModal(null)} />
      <AcceptableUsePolicyModal isOpen={activeLegalModal === 'aup'} onClose={() => setActiveLegalModal(null)} />
      <SecurityOverviewModal isOpen={activeLegalModal === 'security'} onClose={() => setActiveLegalModal(null)} />
    </div>
  );
};
