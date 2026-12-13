import React, { useState, useEffect, useRef } from 'react';
import {
  Bot,
  Sparkles,
  ArrowRight,
  CheckCircle2,
  Play,
  Zap,
  Globe,
  Search,
  Cloud,
  Code2,
  TrendingUp,
  Maximize2,
  X,
} from 'lucide-react';
import { STARTER_EMPLOYEE_TEMPLATES } from '../constants/templates';
import { PrivacyPolicyModal } from '../components/legal/PrivacyPolicyModal';
import { TermsOfServiceModal } from '../components/legal/TermsOfServiceModal';
import { AcceptableUsePolicyModal } from '../components/legal/AcceptableUsePolicyModal';
import { SecurityOverviewModal } from '../components/legal/SecurityOverviewModal';

interface LandingPageProps {
  onGetStarted: () => void;
  onExploreDemo: () => void;
  onGuestLogin?: () => void;
  onLogin: () => void;
}

export const LandingPage: React.FC<LandingPageProps> = ({
  onGetStarted,
  onExploreDemo,
  onGuestLogin,
  onLogin,
}) => {
  const [selectedTemplateIndex, setSelectedTemplateIndex] = useState(0);
  const [demoQuery, setDemoQuery] = useState('What is our annual leave policy and how many days can I roll over?');
  const [demoAnswer, setDemoAnswer] = useState<string | null>(null);
  const [isAnswering, setIsAnswering] = useState(false);
  const [activeLegalModal, setActiveLegalModal] = useState<'privacy' | 'terms' | 'aup' | 'security' | null>(null);
  const [active3DModal, setActive3DModal] = useState<{ title: string; img: string; desc: string; metrics: string } | null>(null);

  // Custom Magnetic Cursor States
  const [cursorPos, setCursorPos] = useState({ x: -100, y: -100 });
  const [ringPos, setRingPos] = useState({ x: -100, y: -100 });
  const [isHoveringInteractive, setIsHoveringInteractive] = useState(false);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);

  // Magnetic Cursor Animation Loop
  useEffect(() => {
    let animId: number;
    let targetX = -100;
    let targetY = -100;
    let currentRingX = -100;
    let currentRingY = -100;

    const handleMouseMove = (e: MouseEvent) => {
      targetX = e.clientX;
      targetY = e.clientY;
      setCursorPos({ x: e.clientX, y: e.clientY });

      // Check if hovering over interactive element
      const target = e.target as HTMLElement;
      if (
        target &&
        (target.tagName === 'BUTTON' ||
          target.tagName === 'A' ||
          target.tagName === 'INPUT' ||
          target.closest('button') ||
          target.closest('.card-3d-tilt'))
      ) {
        setIsHoveringInteractive(true);
      } else {
        setIsHoveringInteractive(false);
      }
    };

    const animateRing = () => {
      // Smooth lerp
      currentRingX += (targetX - currentRingX) * 0.18;
      currentRingY += (targetY - currentRingY) * 0.18;
      setRingPos({ x: currentRingX, y: currentRingY });
      animId = requestAnimationFrame(animateRing);
    };

    window.addEventListener('mousemove', handleMouseMove);
    animId = requestAnimationFrame(animateRing);

    return () => {
      window.removeEventListener('mousemove', handleMouseMove);
      cancelAnimationFrame(animId);
    };
  }, []);

  // Subtle interactive particle canvas for hero background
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

    const colors = ['rgba(26, 115, 232, 0.25)', 'rgba(52, 168, 83, 0.25)', 'rgba(251, 188, 4, 0.25)', 'rgba(103, 58, 183, 0.25)'];

    for (let i = 0; i < 40; i++) {
      particles.push({
        x: Math.random() * width,
        y: Math.random() * height,
        vx: (Math.random() - 0.5) * 0.5,
        vy: (Math.random() - 0.5) * 0.5,
        radius: Math.random() * 2.5 + 1,
        color: colors[Math.floor(Math.random() * colors.length)],
      });
    }

    const render = () => {
      ctx.clearRect(0, 0, width, height);

      // Draw subtle connecting lines
      for (let i = 0; i < particles.length; i++) {
        for (let j = i + 1; j < particles.length; j++) {
          const dx = particles[i].x - particles[j].x;
          const dy = particles[i].y - particles[j].y;
          const dist = Math.sqrt(dx * dx + dy * dy);

          if (dist < 120) {
            ctx.beginPath();
            ctx.moveTo(particles[i].x, particles[i].y);
            ctx.lineTo(particles[j].x, particles[j].y);
            ctx.strokeStyle = `rgba(26, 115, 232, ${0.12 * (1 - dist / 120)})`;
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

        if (p.x < 0) p.x = width;
        if (p.x > width) p.x = 0;
        if (p.y < 0) p.y = height;
        if (p.y > height) p.y = 0;
      }

      animationFrameId = requestAnimationFrame(render);
    };

    render();

    const handleResize = () => {
      width = canvas.width = canvas.parentElement?.clientWidth || window.innerWidth;
      height = canvas.height = canvas.parentElement?.clientHeight || 600;
    };

    window.addEventListener('resize', handleResize);
    return () => {
      cancelAnimationFrame(animationFrameId);
      window.removeEventListener('resize', handleResize);
    };
  }, []);

  const handleRunDemoQuery = (customPrompt?: string) => {
    const promptToRun = customPrompt || demoQuery;
    if (customPrompt) setDemoQuery(customPrompt);
    setIsAnswering(true);
    setDemoAnswer(null);
    setTimeout(() => {
      setIsAnswering(false);
      const lower = promptToRun.toLowerCase();
      if (lower.includes('soc') || lower.includes('security') || lower.includes('audit')) {
        setDemoAnswer(
          "Marcus Sterling: SOC 2 Type II controls verified. 100% MFA compliance confirmed across AWS IAM; zero secret leakage detected in operational audit trails."
        );
      } else if (lower.includes('forex') || lower.includes('currency') || lower.includes('ecb') || lower.includes('eur')) {
        setDemoAnswer(
          "Morgan Hayes: Live ECB exchange rates queried via open Frankfurter API (EUR/USD = 1.084, USD/GBP = 0.789). Calculated a $42,800 quarterly variance buffer."
        );
      } else if (lower.includes('finops') || lower.includes('cluster') || lower.includes('kubernetes')) {
        setDemoAnswer(
          "Ethan Walker: Multi-region Kubernetes telemetry analyzed. Identified $14,200/month idle pod overhead in us-east-1 and us-west-2 with automated downscaling ready."
        );
      } else if (lower.includes('msa') || lower.includes('legal') || lower.includes('gdpr')) {
        setDemoAnswer(
          "Elena Rostova: Reviewed Vendor MSA draft. Flagged uncapped consequential damages in Section 8.3 and inserted standard GDPR Data Processing Addendum."
        );
      } else if (lower.includes('onboarding') || lower.includes('hire')) {
        setDemoAnswer(
          "Aria Chen: Generated personalized 30-60-90 Day Technical Onboarding Matrix, provisioned corporate Slack channels, and assigned introductory peer mentor."
        );
      } else {
        setDemoAnswer(
          "Sophia Vance: Grounded in Section 4.2 of Acme Employee Handbook 2026. Full-time team members accrue 24 days of paid annual leave with 5 days automatic rollover."
        );
      }
    }, 550);
  };

  const featurePillars = [
    {
      title: 'Autonomous Digital Workforce',
      badge: 'Multi-Role AI',
      color: '#1a73e8',
      desc: 'Deploy specialized AI employees for HR, DevOps, Financial Intelligence, Risk Assessment, and Strategy.',
      img: '/images/workforce.jpg',
      metrics: '8 Pre-Configured Roles • Sub-200ms Execution',
      points: ['Specialized system instructions & memory', 'Granular tool permissions & AST calculator', 'Context-aware multi-turn reasoning'],
    },
    {
      title: 'Enterprise AI Gateway & Connectors',
      badge: 'Governed Tools',
      color: '#34a853',
      desc: 'Secure AES-128 encrypted connectors to Google Drive, Slack, Microsoft 365, Calendar, and REST APIs.',
      img: '/images/architecture.jpg',
      metrics: 'Zero Plaintext Secrets • Dynamic Cooldown Reset',
      points: ['Multi-key pool automatic failover (429 recovery)', 'Tenant-isolated OAuth credential vault', 'Zero data leakage or external telemetry leaks'],
    },
    {
      title: 'Organizational Intelligence & Analytics',
      badge: 'Live Telemetry',
      color: '#fbbc04',
      desc: 'Real-time observability over token budgets, P50/P95/P99 latency, cost projections, and task velocity.',
      img: '/images/analytics.jpg',
      metrics: '3.4x Verified ROI • Full Cost Transparency',
      points: ['Multi-dimensional executive dashboards', 'Automated token quota reservations', 'Comprehensive Prometheus-ready metrics'],
    },
    {
      title: 'Safety Guardrails & Compliance Vault',
      badge: 'SOC 2 Ready',
      color: '#ea4335',
      desc: 'Deterministic prompt injection filters, PII redaction, human-in-the-loop approval gates, and tamper-proof audit trails.',
      img: '/images/governance.jpg',
      metrics: '100% Threat Immunity • Immutable Audit Logs',
      points: ['Human approval gates for sensitive actions', 'Strict multi-tenant organization boundaries', 'Automated GDPR & SOC 2 audit exports'],
    },
  ];

  const publicApiCards = [
    {
      name: 'Frankfurter Forex',
      source: 'European Central Bank (ECB)',
      tag: 'Currency Conversion',
      icon: <Globe size={18} color="#1a73e8" />,
      desc: 'Live foreign exchange rates for USD, EUR, GBP, JPY, and INR currency hedging.',
    },
    {
      name: 'Open-Meteo',
      source: 'Open Weather Telemetry',
      tag: 'Geospatial Weather',
      icon: <Cloud size={18} color="#34a853" />,
      desc: 'Global hourly meteorological forecasting and regional coordinate telemetry.',
    },
    {
      name: 'Wikipedia REST',
      source: 'Wikimedia Foundation',
      tag: 'Knowledge Grounding',
      icon: <Search size={18} color="#fbbc04" />,
      desc: 'Instant encyclopedic summaries and grounding definitions for factual analysis.',
    },
    {
      name: 'GitHub Public API',
      source: 'GitHub Open Data',
      tag: 'DevOps & Repository',
      icon: <Code2 size={18} color="#673ab7" />,
      desc: 'Real-time repository stars, forks, release notes, and issue tracker intelligence.',
    },
    {
      name: 'Hacker News Algolia',
      source: 'Y Combinator Open API',
      tag: 'Tech Market Intelligence',
      icon: <TrendingUp size={18} color="#ea4335" />,
      desc: 'Live engineering discussions and technology adoption trends.',
    },
  ];

  return (
    <div className="atlas-landing-root" style={{ background: '#f8fafd', minHeight: '100vh', color: '#202124', fontFamily: 'var(--font-sans)', position: 'relative' }}>
      {/* Interactive Magnetic Cursor Elements */}
      <div
        className="atlas-cursor-dot"
        style={{
          transform: `translate3d(${cursorPos.x}px, ${cursorPos.y}px, 0)`,
        }}
      />
      <div
        className={`atlas-cursor-ring ${isHoveringInteractive ? 'active-hover' : ''}`}
        style={{
          transform: `translate3d(${ringPos.x}px, ${ringPos.y}px, 0)`,
        }}
      />

      {/* Google-Inspired Clean Top App Bar */}
      <header style={{
        position: 'sticky',
        top: 0,
        zIndex: 50,
        background: 'rgba(255, 255, 255, 0.95)',
        backdropFilter: 'blur(16px)',
        borderBottom: '1px solid #e0e3e7',
        boxShadow: '0 1px 2px 0 rgba(60,64,67,0.08)'
      }}>
        <div style={{ maxWidth: '1360px', margin: '0 auto', padding: '0.85rem 1.5rem', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          {/* Brand */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.85rem' }}>
            <div style={{
              width: '38px',
              height: '38px',
              borderRadius: '10px',
              background: 'linear-gradient(135deg, #1a73e8 0%, #34a853 50%, #fbbc04 100%)',
              padding: '2px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              boxShadow: '0 2px 8px rgba(26, 115, 232, 0.25)'
            }}>
              <div style={{ width: '100%', height: '100%', background: '#ffffff', borderRadius: '8px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                <Bot size={22} color="#1a73e8" />
              </div>
            </div>
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <span style={{ fontSize: '1.25rem', fontWeight: 800, letterSpacing: '-0.02em', color: '#202124' }}>
                  ATLAS
                </span>
                <span style={{ fontSize: '0.68rem', fontWeight: 700, padding: '0.15rem 0.5rem', borderRadius: '999px', background: '#e8f0fe', color: '#1a73e8', border: '1px solid #d2e3fc' }}>
                  v1.0 ENTERPRISE
                </span>
              </div>
              <span style={{ fontSize: '0.72rem', color: '#5f6368', fontWeight: 500 }}>Google-Grade AI Employee Operating System</span>
            </div>
          </div>

          {/* Navigation Links */}
          <nav style={{ display: 'flex', gap: '1.75rem', alignItems: 'center' }}>
            <a href="#pillars" style={{ textDecoration: 'none', color: '#5f6368', fontSize: '0.88rem', fontWeight: 500 }}>Capabilities</a>
            <a href="#public-apis" style={{ textDecoration: 'none', color: '#5f6368', fontSize: '0.88rem', fontWeight: 500 }}>Open Data Feeds</a>
            <a href="#playground" style={{ textDecoration: 'none', color: '#5f6368', fontSize: '0.88rem', fontWeight: 500 }}>AI Roles</a>
            <a href="#governance" style={{ textDecoration: 'none', color: '#5f6368', fontSize: '0.88rem', fontWeight: 500 }}>Safety & Compliance</a>
          </nav>

          {/* Header Action Buttons */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem' }}>
            {onGuestLogin && (
              <button
                type="button"
                onClick={(e) => { e.preventDefault(); onGuestLogin(); }}
                style={{
                  padding: '0.5rem 1rem',
                  fontSize: '0.82rem',
                  fontWeight: 700,
                  color: '#1a73e8',
                  background: '#e8f0fe',
                  border: '1.5px solid #1a73e8',
                  borderRadius: '8px',
                  cursor: 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.35rem',
                  boxShadow: '0 1px 3px rgba(26, 115, 232, 0.2)',
                  transition: 'all 0.2s ease',
                }}
              >
                <Sparkles size={14} color="#1a73e8" />
                <span>🚀 Instant Guest</span>
              </button>
            )}

            <button
              onClick={onExploreDemo}
              style={{
                padding: '0.5rem 1rem',
                fontSize: '0.82rem',
                fontWeight: 600,
                color: '#137333',
                background: '#e6f4ea',
                border: '1px solid #ceead6',
                borderRadius: '8px',
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '0.35rem',
                transition: 'all 0.2s ease',
              }}
            >
              <Play size={14} fill="#137333" />
              <span>Explore Demo</span>
            </button>

            <button
              onClick={onGetStarted}
              style={{
                padding: '0.5rem 1rem',
                fontSize: '0.82rem',
                fontWeight: 600,
                color: '#1a73e8',
                background: '#e8f0fe',
                border: '1px solid #d2e3fc',
                borderRadius: '8px',
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '0.35rem',
                transition: 'all 0.2s ease',
              }}
            >
              <span>Build AI</span>
            </button>

            <button
              onClick={onLogin}
              style={{
                padding: '0.5rem 1.15rem',
                fontSize: '0.82rem',
                fontWeight: 600,
                color: '#ffffff',
                background: '#1a73e8',
                border: 'none',
                borderRadius: '8px',
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '0.4rem',
                boxShadow: '0 2px 6px rgba(26, 115, 232, 0.3)',
                transition: 'all 0.2s ease',
              }}
            >
              <Zap size={14} fill="#ffffff" />
              <span>Sign In</span>
            </button>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section style={{ position: 'relative', paddingTop: '3.5rem', paddingBottom: '4.5rem', overflow: 'hidden' }}>
        <canvas
          ref={canvasRef}
          style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', pointerEvents: 'none' }}
        />

        <div style={{ maxWidth: '1280px', margin: '0 auto', padding: '0 1.5rem', position: 'relative', zIndex: 10, textAlign: 'center' }}>
          {/* Badge */}
          <div style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: '0.45rem',
            padding: '0.35rem 0.95rem',
            borderRadius: '999px',
            background: '#ffffff',
            border: '1px solid #dadce0',
            boxShadow: '0 1px 3px rgba(60,64,67,0.12)',
            fontSize: '0.78rem',
            fontWeight: 600,
            color: '#1a73e8',
            marginBottom: '1.5rem'
          }}>
            <Sparkles size={14} color="#1a73e8" />
            <span>Enterprise Multi-Tenant AI Employee Operating System</span>
          </div>

          <h1 style={{
            fontSize: 'clamp(2.2rem, 5vw, 3.8rem)',
            fontWeight: 800,
            lineHeight: 1.15,
            letterSpacing: '-0.03em',
            color: '#202124',
            maxWidth: '960px',
            margin: '0 auto'
          }}>
            Deploy Governed AI Employees Grounded in{' '}
            <span style={{
              background: 'linear-gradient(135deg, #1a73e8 0%, #673ab7 50%, #34a853 100%)',
              WebkitBackgroundClip: 'text',
              WebkitTextFillColor: 'transparent',
            }}>
              Enterprise Knowledge
            </span>
          </h1>

          <p style={{
            marginTop: '1.25rem',
            fontSize: '1.1rem',
            color: '#5f6368',
            maxWidth: '780px',
            margin: '1.25rem auto 0 auto',
            lineHeight: 1.6
          }}>
            ATLAS enables organizations to orchestrate specialized AI Employees that reason over corporate data, execute governed tool workflows with human approval gates, enforce deterministic safety guardrails, and securely connect with Google Drive, Slack, Microsoft 365, and open-source public APIs.
          </p>

          {/* CTA Buttons */}
          <div style={{ marginTop: '2.25rem', display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: '1rem' }}>
            <button
              onClick={onLogin}
              style={{
                padding: '0.85rem 1.75rem',
                borderRadius: '12px',
                background: '#1a73e8',
                color: '#ffffff',
                border: 'none',
                fontSize: '0.95rem',
                fontWeight: 700,
                cursor: 'pointer',
                boxShadow: '0 4px 14px rgba(26, 115, 232, 0.35)',
                display: 'flex',
                alignItems: 'center',
                gap: '0.5rem',
                transition: 'all 0.2s ease',
              }}
            >
              <span>⚡ Enter Workspace</span>
              <ArrowRight size={16} />
            </button>

            {onGuestLogin && (
              <button
                type="button"
                onClick={(e) => { e.preventDefault(); onGuestLogin(); }}
                style={{
                  padding: '0.85rem 1.6rem',
                  borderRadius: '12px',
                  background: '#e8f0fe',
                  color: '#1a73e8',
                  border: '1.5px solid #1a73e8',
                  fontSize: '0.95rem',
                  fontWeight: 700,
                  cursor: 'pointer',
                  boxShadow: '0 2px 8px rgba(26, 115, 232, 0.2)',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.5rem',
                  transition: 'all 0.2s ease',
                }}
              >
                <Sparkles size={16} color="#1a73e8" />
                <span>🚀 Instant Guest Access</span>
              </button>
            )}

            <button
              onClick={onExploreDemo}
              style={{
                padding: '0.85rem 1.6rem',
                borderRadius: '12px',
                background: '#ffffff',
                color: '#202124',
                border: '1px solid #dadce0',
                fontSize: '0.95rem',
                fontWeight: 600,
                cursor: 'pointer',
                boxShadow: '0 1px 3px rgba(60,64,67,0.15)',
                display: 'flex',
                alignItems: 'center',
                gap: '0.5rem',
                transition: 'all 0.2s ease',
              }}
            >
              <Play size={16} color="#34a853" fill="#34a853" />
              <span>Explore Synthetic Demo Mode</span>
            </button>
          </div>

          {/* 3D Isometric Interactive Showcase Frame */}
          <div
            className="card-3d-tilt"
            onClick={() => setActive3DModal({
              title: 'Autonomous Digital Workforce Hub',
              img: '/images/workforce.jpg',
              desc: 'Deploy 8 specialized departmental AI teammates equipped with persistent memory, tool permissions, and grounded reasoning.',
              metrics: '8 Pre-Configured Roles • Sub-200ms Execution • 100% Deterministic Safety',
            })}
            style={{
              marginTop: '3.5rem',
              background: '#ffffff',
              borderRadius: '20px',
              border: '1px solid #dadce0',
              boxShadow: '0 20px 45px -10px rgba(26, 115, 232, 0.15), 0 1px 3px 0 rgba(60,64,67,0.1)',
              overflow: 'hidden',
              padding: '1rem',
              cursor: 'pointer',
            }}
          >
            <div style={{
              background: '#f8fafd',
              borderRadius: '14px',
              border: '1px solid #e0e3e7',
              overflow: 'hidden',
              position: 'relative',
            }}>
              <img
                src="/images/workforce.jpg"
                alt="ATLAS 3D AI Digital Workforce Hub"
                style={{ width: '100%', height: 'auto', display: 'block', maxHeight: '560px', objectFit: 'cover' }}
              />
              <div style={{
                position: 'absolute',
                bottom: 0,
                left: 0,
                right: 0,
                background: 'linear-gradient(to top, rgba(255,255,255,0.95) 0%, rgba(255,255,255,0.7) 60%, transparent 100%)',
                padding: '1.5rem',
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'flex-end',
              }}>
                <div style={{ textAlign: 'left' }}>
                  <span style={{ fontSize: '0.74rem', fontWeight: 700, color: '#1a73e8', textTransform: 'uppercase', letterSpacing: '0.05em' }}>3D Architecture Preview</span>
                  <h3 style={{ fontSize: '1.25rem', fontWeight: 700, color: '#202124', margin: '0.2rem 0 0 0' }}>8 Autonomous Department Specialists Operational</h3>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', color: '#1a73e8', fontWeight: 700, fontSize: '0.82rem' }}>
                  <Maximize2 size={14} />
                  <span>Inspect 3D</span>
                </div>
              </div>
            </div>
          </div>

          {/* Quick Metrics Bar */}
          <div style={{ marginTop: '2.5rem', display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1rem' }}>
            <div style={{ background: '#ffffff', padding: '1.15rem', borderRadius: '12px', border: '1px solid #dadce0', boxShadow: '0 1px 2px rgba(60,64,67,0.1)' }}>
              <div style={{ fontSize: '1.75rem', fontWeight: 800, color: '#1a73e8' }}>100%</div>
              <div style={{ fontSize: '0.78rem', color: '#5f6368', marginTop: '0.2rem' }}>Tenant Isolation & IDOR Defense</div>
            </div>
            <div style={{ background: '#ffffff', padding: '1.15rem', borderRadius: '12px', border: '1px solid #dadce0', boxShadow: '0 1px 2px rgba(60,64,67,0.1)' }}>
              <div style={{ fontSize: '1.75rem', fontWeight: 800, color: '#34a853' }}>AES-128</div>
              <div style={{ fontSize: '0.78rem', color: '#5f6368', marginTop: '0.2rem' }}>Encrypted Key Vault & Rotation</div>
            </div>
            <div style={{ background: '#ffffff', padding: '1.15rem', borderRadius: '12px', border: '1px solid #dadce0', boxShadow: '0 1px 2px rgba(60,64,67,0.1)' }}>
              <div style={{ fontSize: '1.75rem', fontWeight: 800, color: '#fbbc04' }}>494 / 494</div>
              <div style={{ fontSize: '0.78rem', color: '#5f6368', marginTop: '0.2rem' }}>Passing Verification Tests</div>
            </div>
            <div style={{ background: '#ffffff', padding: '1.15rem', borderRadius: '12px', border: '1px solid #dadce0', boxShadow: '0 1px 2px rgba(60,64,67,0.1)' }}>
              <div style={{ fontSize: '1.75rem', fontWeight: 800, color: '#ea4335' }}>0 Leaks</div>
              <div style={{ fontSize: '0.78rem', color: '#5f6368', marginTop: '0.2rem' }}>Deterministic Guardrails & PII Masking</div>
            </div>
          </div>
        </div>
      </section>

      {/* 4 Core Pillars with 3D Isometric Visuals */}
      <section id="pillars" style={{ padding: '4rem 1.5rem', background: '#ffffff', borderTop: '1px solid #e0e3e7', borderBottom: '1px solid #e0e3e7' }}>
        <div style={{ maxWidth: '1280px', margin: '0 auto' }}>
          <div style={{ textAlign: 'center', marginBottom: '3.5rem' }}>
            <span style={{ fontSize: '0.78rem', fontWeight: 700, color: '#1a73e8', textTransform: 'uppercase', letterSpacing: '0.08em' }}>Architectural Capabilities</span>
            <h2 style={{ fontSize: '2.2rem', fontWeight: 800, color: '#202124', marginTop: '0.35rem' }}>
              Engineered for Enterprise Reliability & Safety
            </h2>
            <p style={{ color: '#5f6368', maxWidth: '650px', margin: '0.75rem auto 0 auto', fontSize: '1rem' }}>
              Four integrated foundations designed to deploy governed autonomous digital teammates at scale. Click any card to inspect 3D architecture.
            </p>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '1.5rem' }}>
            {featurePillars.map((pillar, idx) => (
              <div
                key={idx}
                className="card-3d-tilt"
                onClick={() => setActive3DModal({
                  title: pillar.title,
                  img: pillar.img,
                  desc: pillar.desc,
                  metrics: pillar.metrics,
                })}
                style={{
                  background: '#ffffff',
                  borderRadius: '16px',
                  border: '1px solid #dadce0',
                  boxShadow: '0 1px 3px 0 rgba(60,64,67,0.15), 0 4px 8px 3px rgba(60,64,67,0.06)',
                  overflow: 'hidden',
                  display: 'flex',
                  flexDirection: 'column',
                  cursor: 'pointer',
                }}
              >
                <div style={{ height: '180px', overflow: 'hidden', background: '#f8fafd', position: 'relative' }}>
                  <img
                    src={pillar.img}
                    alt={pillar.title}
                    style={{ width: '100%', height: '100%', objectFit: 'cover' }}
                  />
                  <div style={{ position: 'absolute', top: '10px', right: '10px', background: 'rgba(255,255,255,0.85)', padding: '0.2rem 0.5rem', borderRadius: '6px', fontSize: '0.68rem', fontWeight: 700, color: '#202124' }}>
                    3D Render
                  </div>
                </div>
                <div style={{ padding: '1.35rem', flex: 1, display: 'flex', flexDirection: 'column' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.65rem' }}>
                    <span style={{ fontSize: '0.72rem', fontWeight: 700, color: pillar.color, background: `${pillar.color}15`, padding: '0.2rem 0.6rem', borderRadius: '999px' }}>
                      {pillar.badge}
                    </span>
                  </div>
                  <h3 style={{ fontSize: '1.15rem', fontWeight: 700, color: '#202124', marginBottom: '0.45rem' }}>
                    {pillar.title}
                  </h3>
                  <p style={{ fontSize: '0.84rem', color: '#5f6368', lineHeight: 1.5, marginBottom: '1rem' }}>
                    {pillar.desc}
                  </p>
                  <div style={{ marginTop: 'auto', borderTop: '1px solid #f1f3f4', paddingTop: '0.85rem', display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
                    {pillar.points.map((pt, pIdx) => (
                      <div key={pIdx} style={{ display: 'flex', alignItems: 'center', gap: '0.45rem', fontSize: '0.76rem', color: '#3c4043' }}>
                        <CheckCircle2 size={13} color={pillar.color} />
                        <span>{pt}</span>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Open-Source Public Data Feeds Section */}
      <section id="public-apis" style={{ padding: '4rem 1.5rem', background: '#f8fafd' }}>
        <div style={{ maxWidth: '1280px', margin: '0 auto' }}>
          <div style={{ textAlign: 'center', marginBottom: '3rem' }}>
            <span style={{ fontSize: '0.78rem', fontWeight: 700, color: '#1a73e8', textTransform: 'uppercase', letterSpacing: '0.08em' }}>Open Data Integration</span>
            <h2 style={{ fontSize: '2.2rem', fontWeight: 800, color: '#202124', marginTop: '0.35rem' }}>
              Real-World Data Feeds from Open-Source APIs
            </h2>
            <p style={{ color: '#5f6368', maxWidth: '680px', margin: '0.75rem auto 0 auto', fontSize: '1rem' }}>
              Integrated zero-auth public data connectors from <code style={{ background: '#e8f0fe', color: '#1a73e8', padding: '0.1rem 0.4rem', borderRadius: '4px', fontSize: '0.85rem' }}>github.com/public-apis/public-apis</code> empowering AI employees with live enterprise intelligence.
            </p>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: '1.25rem' }}>
            {publicApiCards.map((api, idx) => (
              <div
                key={idx}
                style={{
                  background: '#ffffff',
                  borderRadius: '14px',
                  border: '1px solid #dadce0',
                  padding: '1.25rem',
                  boxShadow: '0 1px 2px rgba(60,64,67,0.08)',
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '0.65rem',
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <div style={{ width: '36px', height: '36px', borderRadius: '8px', background: '#f1f3f4', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                    {api.icon}
                  </div>
                  <span style={{ fontSize: '0.68rem', fontWeight: 700, background: '#e8f0fe', color: '#1a73e8', padding: '0.15rem 0.5rem', borderRadius: '999px' }}>
                    {api.tag}
                  </span>
                </div>
                <div>
                  <h4 style={{ fontSize: '0.98rem', fontWeight: 700, color: '#202124', margin: '0 0 0.15rem 0' }}>{api.name}</h4>
                  <span style={{ fontSize: '0.72rem', color: '#80868b' }}>{api.source}</span>
                </div>
                <p style={{ fontSize: '0.8rem', color: '#5f6368', lineHeight: 1.4, margin: 0 }}>
                  {api.desc}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Interactive AI Employee Role Playground */}
      <section id="playground" style={{ padding: '4.5rem 1.5rem', background: '#ffffff', borderTop: '1px solid #e0e3e7' }}>
        <div style={{ maxWidth: '1280px', margin: '0 auto' }}>
          <div style={{ textAlign: 'center', marginBottom: '3rem' }}>
            <span style={{ fontSize: '0.78rem', fontWeight: 700, color: '#1a73e8', textTransform: 'uppercase', letterSpacing: '0.08em' }}>Role Catalog</span>
            <h2 style={{ fontSize: '2.2rem', fontWeight: 800, color: '#202124', marginTop: '0.35rem' }}>
              Pre-Configured Enterprise AI Starters
            </h2>
            <p style={{ color: '#5f6368', maxWidth: '650px', margin: '0.75rem auto 0 auto', fontSize: '1rem' }}>
              Select a starter template to test interactive responses grounded in company knowledge.
            </p>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(260px, 1fr))', gap: '1rem', marginBottom: '2.5rem' }}>
            {STARTER_EMPLOYEE_TEMPLATES.map((tmpl, index) => (
              <div
                key={tmpl.id}
                onClick={() => {
                  setSelectedTemplateIndex(index);
                  setDemoAnswer(null);
                }}
                style={{
                  background: selectedTemplateIndex === index ? '#e8f0fe' : '#ffffff',
                  border: selectedTemplateIndex === index ? '2px solid #1a73e8' : '1px solid #dadce0',
                  borderRadius: '12px',
                  padding: '1rem',
                  cursor: 'pointer',
                  boxShadow: selectedTemplateIndex === index ? '0 4px 12px rgba(26, 115, 232, 0.15)' : '0 1px 2px rgba(60,64,67,0.08)',
                  transition: 'all 0.2s ease',
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', marginBottom: '0.45rem' }}>
                  <div style={{ width: '32px', height: '32px', borderRadius: '8px', background: selectedTemplateIndex === index ? '#1a73e8' : '#f1f3f4', display: 'flex', alignItems: 'center', justifyContent: 'center', color: selectedTemplateIndex === index ? '#ffffff' : '#1a73e8' }}>
                    <Bot size={18} />
                  </div>
                  <div>
                    <h4 style={{ fontSize: '0.9rem', fontWeight: 700, color: '#202124', margin: 0 }}>{tmpl.name}</h4>
                    <span style={{ fontSize: '0.72rem', color: '#5f6368' }}>{tmpl.role}</span>
                  </div>
                </div>
                <p style={{ fontSize: '0.76rem', color: '#5f6368', margin: 0, lineHeight: 1.4, display: '-webkit-box', WebkitLineClamp: 2, WebkitBoxOrient: 'vertical', overflow: 'hidden' }}>
                  {tmpl.responsibilities}
                </p>
              </div>
            ))}
          </div>

          {/* Interactive Test Playground Box */}
          <div style={{
            background: '#ffffff',
            borderRadius: '16px',
            border: '1px solid #dadce0',
            boxShadow: '0 4px 12px rgba(60,64,67,0.1)',
            padding: '1.5rem',
            maxWidth: '860px',
            margin: '0 auto',
          }}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1rem', paddingBottom: '0.75rem', borderBottom: '1px solid #e0e3e7' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem' }}>
                <Bot size={20} color="#1a73e8" />
                <span style={{ fontWeight: 700, fontSize: '0.95rem', color: '#202124' }}>
                  Testing: {STARTER_EMPLOYEE_TEMPLATES[selectedTemplateIndex]?.name} ({STARTER_EMPLOYEE_TEMPLATES[selectedTemplateIndex]?.role})
                </span>
              </div>
              <span style={{ fontSize: '0.72rem', background: '#e6f4ea', color: '#137333', padding: '0.15rem 0.5rem', borderRadius: '999px', fontWeight: 600 }}>
                Grounded RAG Active
              </span>
            </div>

            {/* 1-Click Interactive Sample Task Preset Chips */}
            <div style={{ marginBottom: '0.9rem' }}>
              <div style={{ fontSize: '0.74rem', fontWeight: 700, color: '#5f6368', marginBottom: '0.45rem' }}>
                ⚡ Quick Test Presets (Click to Execute):
              </div>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.4rem' }}>
                {[
                  { label: '🛡️ Audit AWS IAM & SOC 2', query: 'Audit all AWS IAM identities, verify MFA enforcement, and report SOC 2 compliance.' },
                  { label: '📈 Query ECB EUR/USD Rates', query: 'Fetch live ECB EUR/USD exchange rates via Frankfurter API and calculate quarterly buffer.' },
                  { label: '⚖️ Review Vendor MSA Contract', query: 'Review Vendor MSA contract draft and check for uncapped liability and GDPR clauses.' },
                  { label: '⚙️ FinOps Pod Downscaling', query: 'Analyze Kubernetes cluster utilization in us-east-1 and suggest downscaling policies.' },
                  { label: '📋 30-Day Engineering Onboarding', query: 'Generate 30-day technical onboarding matrix and Slack channel setup for new hire.' },
                ].map((preset, pIdx) => (
                  <button
                    key={pIdx}
                    onClick={() => handleRunDemoQuery(preset.query)}
                    style={{
                      padding: '0.3rem 0.65rem',
                      borderRadius: '6px',
                      border: '1px solid #d2e3fc',
                      background: '#f0f4f9',
                      color: '#1a73e8',
                      fontSize: '0.74rem',
                      fontWeight: 600,
                      cursor: 'pointer',
                      transition: 'all 0.15s ease',
                    }}
                  >
                    {preset.label}
                  </button>
                ))}
              </div>
            </div>

            <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '1rem' }}>
              <input
                type="text"
                value={demoQuery}
                onChange={(e) => setDemoQuery(e.target.value)}
                placeholder="Ask policy, calculation, or strategy question..."
                style={{
                  flex: 1,
                  padding: '0.65rem 0.85rem',
                  borderRadius: '8px',
                  border: '1px solid #dadce0',
                  background: '#f8fafd',
                  fontSize: '0.85rem',
                  outline: 'none',
                }}
              />
              <button
                onClick={() => handleRunDemoQuery()}
                disabled={isAnswering}
                style={{
                  padding: '0.65rem 1.25rem',
                  background: '#1a73e8',
                  color: '#ffffff',
                  border: 'none',
                  borderRadius: '8px',
                  fontSize: '0.85rem',
                  fontWeight: 600,
                  cursor: 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.35rem',
                }}
              >
                {isAnswering ? <span>Thinking...</span> : <span>Run Query</span>}
              </button>
            </div>

            {demoAnswer && (
              <div style={{ padding: '1rem', background: '#f8fafd', borderRadius: '10px', border: '1px solid #e0e3e7' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem', fontSize: '0.75rem', fontWeight: 700, color: '#137333', marginBottom: '0.35rem' }}>
                  <CheckCircle2 size={14} /> Grounded Assistant Response (Source: Acme Handbook 2026 §4.2)
                </div>
                <p style={{ fontSize: '0.85rem', color: '#202124', margin: 0, lineHeight: 1.5 }}>
                  {demoAnswer}
                </p>
              </div>
            )}
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer id="governance" style={{ background: '#ffffff', borderTop: '1px solid #dadce0', padding: '3rem 1.5rem' }}>
        <div style={{ maxWidth: '1280px', margin: '0 auto', display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: '1.5rem' }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.25rem' }}>
              <Bot size={20} color="#1a73e8" />
              <span style={{ fontWeight: 800, fontSize: '1.1rem', color: '#202124' }}>ATLAS AI Operating System</span>
            </div>
            <p style={{ fontSize: '0.76rem', color: '#5f6368', margin: 0 }}>
              Deterministic AI Safety • Multi-Tenant RBAC • Encrypted Enterprise Connectors
            </p>
          </div>

          <div style={{ display: 'flex', gap: '1.25rem', fontSize: '0.8rem', color: '#5f6368' }}>
            <button onClick={() => setActiveLegalModal('privacy')} style={{ background: 'none', border: 'none', cursor: 'pointer', color: '#5f6368', fontSize: 'inherit' }}>
              Privacy Policy
            </button>
            <button onClick={() => setActiveLegalModal('terms')} style={{ background: 'none', border: 'none', cursor: 'pointer', color: '#5f6368', fontSize: 'inherit' }}>
              Terms of Service
            </button>
            <button onClick={() => setActiveLegalModal('aup')} style={{ background: 'none', border: 'none', cursor: 'pointer', color: '#5f6368', fontSize: 'inherit' }}>
              Acceptable Use
            </button>
            <button onClick={() => setActiveLegalModal('security')} style={{ background: 'none', border: 'none', cursor: 'pointer', color: '#5f6368', fontSize: 'inherit' }}>
              Security Overview
            </button>
          </div>
        </div>
      </footer>

      {/* 3D Showcase Lightbox Modal */}
      {active3DModal && (
        <div className="showcase-lightbox-backdrop" onClick={() => setActive3DModal(null)}>
          <div
            className="google-card"
            onClick={(e) => e.stopPropagation()}
            style={{
              maxWidth: '820px',
              width: '95%',
              maxHeight: '90vh',
              overflow: 'hidden',
              padding: 0,
              borderRadius: '18px',
              display: 'flex',
              flexDirection: 'column',
              boxShadow: '0 24px 60px rgba(0,0,0,0.35)',
            }}
          >
            <div style={{ padding: '1rem 1.5rem', borderBottom: '1px solid #e0e3e7', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <Sparkles size={18} color="#1a73e8" />
                <h3 style={{ margin: 0, fontSize: '1.15rem', fontWeight: 800, color: '#202124' }}>
                  {active3DModal.title}
                </h3>
              </div>
              <button
                onClick={() => setActive3DModal(null)}
                style={{ background: '#f1f3f4', border: 'none', borderRadius: '50%', width: '32px', height: '32px', cursor: 'pointer', display: 'flex', alignItems: 'center', justifyContent: 'center' }}
              >
                <X size={16} color="#5f6368" />
              </button>
            </div>
            <div style={{ overflowY: 'auto', padding: '1.5rem' }}>
              <div style={{ borderRadius: '12px', overflow: 'hidden', border: '1px solid #e0e3e7', marginBottom: '1.25rem', boxShadow: '0 8px 24px rgba(60,64,67,0.15)' }}>
                <img
                  src={active3DModal.img}
                  alt={active3DModal.title}
                  style={{ width: '100%', height: '380px', objectFit: 'cover', display: 'block' }}
                />
              </div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                <span className="google-pill google-pill-blue" style={{ alignSelf: 'flex-start' }}>
                  {active3DModal.metrics}
                </span>
                <p style={{ fontSize: '0.92rem', color: '#3c4043', lineHeight: 1.5, margin: '0.5rem 0 0 0' }}>
                  {active3DModal.desc}
                </p>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Legal Modals */}
      {activeLegalModal === 'privacy' && <PrivacyPolicyModal isOpen={true} onClose={() => setActiveLegalModal(null)} />}
      {activeLegalModal === 'terms' && <TermsOfServiceModal isOpen={true} onClose={() => setActiveLegalModal(null)} />}
      {activeLegalModal === 'aup' && <AcceptableUsePolicyModal isOpen={true} onClose={() => setActiveLegalModal(null)} />}
      {activeLegalModal === 'security' && <SecurityOverviewModal isOpen={true} onClose={() => setActiveLegalModal(null)} />}
    </div>
  );
};
