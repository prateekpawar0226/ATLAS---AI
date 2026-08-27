import React, { useState } from 'react';
import {
  Workflow,
  Play,
  Bot,
  Globe,
  ShieldCheck,
  Send,
  Clock,
  ArrowRight,
  CheckCircle2,
  Sparkles,
  Zap,
  Volume2,
} from 'lucide-react';
import { audioSynthesizer } from '../utils/audioSynthesis';

interface WorkflowNode {
  id: string;
  type: 'trigger' | 'employee' | 'public_api' | 'approval' | 'notification';
  title: string;
  subtitle: string;
  icon: React.ReactNode;
  color: string;
  status: 'idle' | 'running' | 'success' | 'paused';
  outputSummary?: string;
}

export const VisualWorkflowBuilder: React.FC = () => {
  const [pipelineName] = useState('Enterprise Multi-Agent Audit & Forex Hedging Pipeline');
  const [isSimulating, setIsSimulating] = useState(false);
  const [activeStepIndex, setActiveStepIndex] = useState<number>(-1);
  const [isSpeaking, setIsSpeaking] = useState(false);

  const initialNodes: WorkflowNode[] = [
    {
      id: 'node-1',
      type: 'trigger',
      title: 'Schedule Trigger (Cron)',
      subtitle: 'Runs Daily at 08:00 AM UTC',
      icon: <Clock size={16} color="#1a73e8" />,
      color: '#1a73e8',
      status: 'idle',
      outputSummary: 'Triggered by autonomous cron schedule (0 8 * * *)',
    },
    {
      id: 'node-2',
      type: 'employee',
      title: 'Sophia Vance (Strategy Lead)',
      subtitle: 'Deconstruct Multi-Disciplinary Objectives',
      icon: <Bot size={16} color="#673ab7" />,
      color: '#673ab7',
      status: 'idle',
      outputSummary: 'Synthesized 3 strategic vectors and delegated domain sub-tasks',
    },
    {
      id: 'node-3',
      type: 'public_api',
      title: 'Open Data: Frankfurter ECB Forex',
      subtitle: 'Query Live EUR/USD/GBP Exchange Rates',
      icon: <Globe size={16} color="#34a853" />,
      color: '#34a853',
      status: 'idle',
      outputSummary: 'Received live ECB rates: EUR/USD = 1.084, USD/GBP = 0.789',
    },
    {
      id: 'node-4',
      type: 'employee',
      title: 'Morgan Hayes (FinOps AI)',
      subtitle: 'Calculate Currency Variance & Hedging Buffer',
      icon: <Bot size={16} color="#fbbc04" />,
      color: '#fbbc04',
      status: 'idle',
      outputSummary: 'Calculated $34,500 quarterly efficiency gain and hedged EUR exposure',
    },
    {
      id: 'node-5',
      type: 'approval',
      title: 'Human-in-the-Loop Approval Gate',
      subtitle: 'Chief Financial Officer / Security Director Review',
      icon: <ShieldCheck size={16} color="#ea4335" />,
      color: '#ea4335',
      status: 'idle',
      outputSummary: 'Cryptographic approval token signed by Workspace Owner (Admin)',
    },
    {
      id: 'node-6',
      type: 'notification',
      title: 'Enterprise Slack & Teams Broadcast',
      subtitle: 'Publish Executive Briefing to #general-executive',
      icon: <Send size={16} color="#007b83" />,
      color: '#007b83',
      status: 'idle',
      outputSummary: 'Dispatched formatted Block Kit summary to corporate channels',
    },
  ];

  const [nodes, setNodes] = useState<WorkflowNode[]>(initialNodes);

  const handleRunSimulation = () => {
    setIsSimulating(true);
    setActiveStepIndex(0);

    // Reset all nodes
    setNodes((prev) => prev.map((n) => ({ ...n, status: 'idle' })));

    let currentIdx = 0;
    const interval = setInterval(() => {
      if (currentIdx < initialNodes.length) {
        setNodes((prev) =>
          prev.map((n, idx) => {
            if (idx < currentIdx) return { ...n, status: 'success' };
            if (idx === currentIdx) return { ...n, status: 'running' };
            return { ...n, status: 'idle' };
          })
        );
        setActiveStepIndex(currentIdx);
        currentIdx++;
      } else {
        clearInterval(interval);
        setNodes((prev) => prev.map((n) => ({ ...n, status: 'success' })));
        setIsSimulating(false);
        setActiveStepIndex(-1);
      }
    }, 900);
  };

  const handleSpeakBriefing = () => {
    if (isSpeaking) {
      audioSynthesizer.stop();
      setIsSpeaking(false);
      return;
    }

    const script =
      "Sophia Vance reporting. The autonomous multi-agent audit and foreign exchange pipeline has executed successfully. Live ECB exchange rates have been incorporated, with 34 thousand 500 dollars in quarterly efficiency gains verified. All SOC 2 security guardrails are fully passing.";

    setIsSpeaking(true);
    audioSynthesizer.speak(
      script,
      'Sophia Vance',
      () => setIsSpeaking(true),
      () => setIsSpeaking(false)
    );
  };

  return (
    <div style={{ padding: '1.5rem', maxWidth: '1280px', margin: '0 auto' }}>
      {/* Header */}
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          marginBottom: '1.5rem',
          flexWrap: 'wrap',
          gap: '1rem',
        }}
      >
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem' }}>
            <div
              style={{
                width: '36px',
                height: '36px',
                borderRadius: '10px',
                background: 'linear-gradient(135deg, #1a73e8 0%, #34a853 100%)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}
            >
              <Workflow size={20} color="#ffffff" />
            </div>
            <div>
              <h2 style={{ fontSize: '1.35rem', fontWeight: 800, color: '#202124', margin: 0 }}>
                Visual Workflow Designer
              </h2>
              <p style={{ fontSize: '0.82rem', color: '#5f6368', margin: 0 }}>
                Drag-and-drop multi-agent pipelines with open public data feeds and human approval gates.
              </p>
            </div>
          </div>
        </div>

        {/* Action Controls */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem' }}>
          <button
            onClick={handleSpeakBriefing}
            style={{
              padding: '0.55rem 1rem',
              borderRadius: '8px',
              border: isSpeaking ? '1px solid #1a73e8' : '1px solid #dadce0',
              background: isSpeaking ? '#e8f0fe' : '#ffffff',
              color: isSpeaking ? '#1a73e8' : '#3c4043',
              fontSize: '0.82rem',
              fontWeight: 600,
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              gap: '0.4rem',
              boxShadow: '0 1px 2px rgba(60,64,67,0.08)',
            }}
          >
            <Volume2 size={15} color={isSpeaking ? '#1a73e8' : '#5f6368'} />
            <span>{isSpeaking ? 'Playing Voice Briefing...' : 'Listen Audio Briefing'}</span>
          </button>

          <button
            onClick={handleRunSimulation}
            disabled={isSimulating}
            className="google-btn-primary"
            style={{
              padding: '0.55rem 1.25rem',
              fontSize: '0.82rem',
              display: 'flex',
              alignItems: 'center',
              gap: '0.45rem',
            }}
          >
            <Play size={14} fill="#ffffff" />
            <span>{isSimulating ? 'Simulating Pipeline Flow...' : 'Test Run Simulation'}</span>
          </button>
        </div>
      </div>

      {/* Interactive Workflow Canvas */}
      <div
        className="google-card"
        style={{
          padding: '1.75rem',
          background: '#ffffff',
          borderRadius: '16px',
          border: '1px solid #dadce0',
          boxShadow: '0 1px 3px rgba(60,64,67,0.1)',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1.5rem', paddingBottom: '0.75rem', borderBottom: '1px solid #e0e3e7' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <span style={{ fontSize: '0.95rem', fontWeight: 700, color: '#202124' }}>
              {pipelineName}
            </span>
            <span className="google-pill google-pill-blue">
              <Zap size={11} />
              <span>6 Connected Nodes</span>
            </span>
          </div>

          <span style={{ fontSize: '0.76rem', color: '#5f6368' }}>
            Status: {isSimulating ? '🚀 Live Execution in Progress' : '✅ Ready for Trigger'}
          </span>
        </div>

        {/* Node Stream Flow */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', position: 'relative' }}>
          {nodes.map((node, idx) => {
            const isCurrent = activeStepIndex === idx;
            const isDone = node.status === 'success';

            return (
              <div key={node.id} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
                <div
                  className="card-3d-tilt"
                  style={{
                    width: '100%',
                    maxWidth: '780px',
                    background: isCurrent ? '#f0f4f9' : '#ffffff',
                    borderRadius: '14px',
                    border: isCurrent
                      ? `2px solid ${node.color}`
                      : isDone
                      ? '1px solid #34a853'
                      : '1px solid #dadce0',
                    padding: '1.15rem 1.4rem',
                    boxShadow: isCurrent
                      ? `0 8px 24px rgba(26, 115, 232, 0.2)`
                      : '0 1px 3px rgba(60,64,67,0.06)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    transition: 'all 0.2s ease',
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.9rem' }}>
                    <div
                      style={{
                        width: '38px',
                        height: '38px',
                        borderRadius: '10px',
                        background: `${node.color}15`,
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                      }}
                    >
                      {node.icon}
                    </div>
                    <div>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem' }}>
                        <span style={{ fontSize: '0.72rem', fontWeight: 700, color: node.color, textTransform: 'uppercase' }}>
                          Node #{idx + 1} • {node.type}
                        </span>
                      </div>
                      <h4 style={{ fontSize: '0.95rem', fontWeight: 700, color: '#202124', margin: '0.1rem 0' }}>
                        {node.title}
                      </h4>
                      <p style={{ fontSize: '0.78rem', color: '#5f6368', margin: 0 }}>
                        {node.subtitle}
                      </p>
                      {node.outputSummary && (isDone || isCurrent) && (
                        <div style={{ marginTop: '0.4rem', fontSize: '0.75rem', color: '#137333', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
                          <CheckCircle2 size={13} color="#137333" />
                          <span>{node.outputSummary}</span>
                        </div>
                      )}
                    </div>
                  </div>

                  <div>
                    {isCurrent ? (
                      <span className="google-pill google-pill-blue" style={{ animation: 'pulse 1.5s infinite' }}>
                        <Sparkles size={12} />
                        <span>Executing...</span>
                      </span>
                    ) : isDone ? (
                      <span className="google-pill google-pill-green">
                        <CheckCircle2 size={12} />
                        <span>Completed</span>
                      </span>
                    ) : (
                      <span className="google-pill google-pill-yellow">
                        <span>Standby</span>
                      </span>
                    )}
                  </div>
                </div>

                {/* Connection Arrow */}
                {idx < nodes.length - 1 && (
                  <div style={{ height: '24px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                    <ArrowRight size={16} color={isDone ? '#34a853' : '#dadce0'} style={{ transform: 'rotate(90deg)' }} />
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};
