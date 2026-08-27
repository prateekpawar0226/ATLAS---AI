import React, { useState } from 'react';
import {
  Clock,
  Play,
  Pause,
  Bot,
  CheckCircle2,
  Activity,
} from 'lucide-react';

interface ScheduleItem {
  id: string;
  title: string;
  assigned_employee_name: string;
  frequency: string;
  cron_expression: string;
  status: 'ACTIVE' | 'PAUSED';
  prompt_payload: string;
  last_run_at: string | null;
  next_run_at: string | null;
  run_count: number;
}

export const ScheduledCronCenter: React.FC = () => {
  const [schedules, setSchedules] = useState<ScheduleItem[]>([
    {
      id: 'sched-soc2-daily-01',
      title: 'Daily SOC 2 & IAM Identity Governance Audit',
      assigned_employee_name: 'Marcus Sterling',
      frequency: 'DAILY',
      cron_expression: '0 8 * * *',
      status: 'ACTIVE',
      prompt_payload: 'Audit all IAM identities, verify MFA compliance, and inspect zero-trust network logs.',
      last_run_at: '2026-08-19T08:00:00Z',
      next_run_at: '2026-08-20T08:00:00Z',
      run_count: 42,
    },
    {
      id: 'sched-forex-weekly-02',
      title: 'Weekly European Subsidiary FX Exposure & Hedging Report',
      assigned_employee_name: 'Morgan Hayes',
      frequency: 'WEEKLY',
      cron_expression: '0 9 * * 1',
      status: 'ACTIVE',
      prompt_payload: 'Fetch latest ECB rates via Frankfurter API and calculate foreign exchange currency variance buffers.',
      last_run_at: '2026-08-17T09:00:00Z',
      next_run_at: '2026-08-24T09:00:00Z',
      run_count: 18,
    },
    {
      id: 'sched-finops-monthly-03',
      title: 'Monthly Kubernetes FinOps & Idle Resource Downscaling',
      assigned_employee_name: 'Ethan Walker',
      frequency: 'MONTHLY',
      cron_expression: '0 0 1 * *',
      status: 'ACTIVE',
      prompt_payload: 'Inspect compute utilization across us-east-1 and us-west-2 clusters; generate downscaling recommendations.',
      last_run_at: '2026-08-01T00:00:00Z',
      next_run_at: '2026-09-01T00:00:00Z',
      run_count: 6,
    },
  ]);

  const [triggeringId, setTriggeringId] = useState<string | null>(null);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);

  const handleTriggerNow = (id: string) => {
    setTriggeringId(id);
    setTimeout(() => {
      setSchedules((prev) =>
        prev.map((s) =>
          s.id === id
            ? { ...s, run_count: s.run_count + 1, last_run_at: new Date().toISOString() }
            : s
        )
      );
      setTriggeringId(null);
      setSuccessMessage(`Successfully triggered scheduled task execution!`);
      setTimeout(() => setSuccessMessage(null), 3000);
    }, 800);
  };

  const handleToggle = (id: string) => {
    setSchedules((prev) =>
      prev.map((s) =>
        s.id === id
          ? { ...s, status: s.status === 'ACTIVE' ? 'PAUSED' : 'ACTIVE' }
          : s
      )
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
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem' }}>
          <div
            style={{
              width: '36px',
              height: '36px',
              borderRadius: '10px',
              background: 'linear-gradient(135deg, #1a73e8 0%, #fbbc04 100%)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            <Clock size={20} color="#ffffff" />
          </div>
          <div>
            <h2 style={{ fontSize: '1.35rem', fontWeight: 800, color: '#202124', margin: 0 }}>
              Autonomous Task Scheduler
            </h2>
            <p style={{ fontSize: '0.82rem', color: '#5f6368', margin: 0 }}>
              Configure proactive recurring schedules for continuous audits, FX scrapes, and FinOps optimizations.
            </p>
          </div>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <span className="google-pill google-pill-green">
            <Activity size={12} />
            <span>3 Active Autonomous Schedules</span>
          </span>
        </div>
      </div>

      {successMessage && (
        <div
          style={{
            background: '#e6f4ea',
            border: '1px solid #ceead6',
            borderRadius: '10px',
            padding: '0.75rem 1rem',
            color: '#137333',
            fontSize: '0.84rem',
            fontWeight: 600,
            marginBottom: '1.25rem',
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem',
          }}
        >
          <CheckCircle2 size={16} color="#137333" />
          <span>{successMessage}</span>
        </div>
      )}

      {/* Schedules Grid */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(340px, 1fr))', gap: '1.25rem' }}>
        {schedules.map((sched) => (
          <div
            key={sched.id}
            className="google-card"
            style={{
              padding: '1.4rem',
              borderRadius: '14px',
              background: '#ffffff',
              border: sched.status === 'ACTIVE' ? '1px solid #dadce0' : '1px dashed #dadce0',
              opacity: sched.status === 'ACTIVE' ? 1 : 0.75,
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-between',
            }}
          >
            <div>
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '0.65rem' }}>
                <span className={`google-pill ${sched.status === 'ACTIVE' ? 'google-pill-blue' : 'google-pill-yellow'}`}>
                  <Clock size={11} />
                  <span>{sched.frequency} • {sched.cron_expression}</span>
                </span>
                <span style={{ fontSize: '0.72rem', color: '#5f6368', fontWeight: 600 }}>
                  {sched.run_count} Total Runs
                </span>
              </div>

              <h4 style={{ fontSize: '1.05rem', fontWeight: 700, color: '#202124', margin: '0 0 0.4rem 0' }}>
                {sched.title}
              </h4>

              <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem', marginBottom: '0.75rem' }}>
                <Bot size={15} color="#1a73e8" />
                <span style={{ fontSize: '0.8rem', fontWeight: 600, color: '#1a73e8' }}>
                  Assigned: {sched.assigned_employee_name}
                </span>
              </div>

              <p style={{ fontSize: '0.8rem', color: '#5f6368', lineHeight: 1.4, margin: '0 0 1rem 0' }}>
                {sched.prompt_payload}
              </p>
            </div>

            <div style={{ borderTop: '1px solid #f1f3f4', paddingTop: '0.85rem', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
              <div style={{ fontSize: '0.72rem', color: '#80868b' }}>
                Next: {sched.next_run_at ? new Date(sched.next_run_at).toLocaleDateString() : 'N/A'}
              </div>

              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <button
                  onClick={() => handleToggle(sched.id)}
                  style={{
                    padding: '0.35rem 0.65rem',
                    borderRadius: '6px',
                    border: '1px solid #dadce0',
                    background: '#ffffff',
                    fontSize: '0.75rem',
                    cursor: 'pointer',
                    color: '#5f6368',
                  }}
                >
                  {sched.status === 'ACTIVE' ? <Pause size={13} /> : <Play size={13} />}
                </button>

                <button
                  onClick={() => handleTriggerNow(sched.id)}
                  disabled={triggeringId === sched.id}
                  style={{
                    padding: '0.35rem 0.85rem',
                    borderRadius: '6px',
                    border: 'none',
                    background: '#1a73e8',
                    color: '#ffffff',
                    fontSize: '0.75rem',
                    fontWeight: 600,
                    cursor: 'pointer',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.35rem',
                  }}
                >
                  <Play size={12} fill="#ffffff" />
                  <span>{triggeringId === sched.id ? 'Running...' : 'Run Now'}</span>
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
