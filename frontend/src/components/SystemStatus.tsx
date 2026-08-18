import React, { useState } from 'react';
import {
  Server,
  Database,
  Globe,
  Clock,
  CheckCircle2,
  XCircle,
  AlertTriangle,
  Code2,
  Layers,
  ShieldCheck,
  ChevronDown,
  ChevronUp
} from 'lucide-react';
import { HealthCheckState } from '../types';
import { DashboardCard } from './DashboardCard';

interface SystemStatusProps {
  state: HealthCheckState;
}

export const SystemStatus: React.FC<SystemStatusProps> = ({ state }) => {
  const [showRawJson, setShowRawJson] = useState(false);
  const { data, isLoading, error, clientLatencyMs, lastChecked } = state;

  const isOnline = !!data && !error;
  const dbStatus = data?.database?.status || 'disconnected';
  const isDbConnected = dbStatus === 'connected';

  return (
    <div className="system-status-container">
      {/* Metric Cards Grid */}
      <div className="status-grid">
        {/* API Status */}
        <DashboardCard
          title="FastAPI Backend"
          icon={<Server size={20} />}
          badge={isLoading ? 'Checking' : isOnline ? 'Online' : 'Offline'}
          badgeType={isLoading ? 'info' : isOnline ? 'success' : 'error'}
        >
          <div className="metric-body">
            <div className="metric-value-row">
              {isOnline ? (
                <CheckCircle2 className="text-success" size={24} />
              ) : (
                <XCircle className="text-error" size={24} />
              )}
              <span className="metric-large-text">
                {isOnline ? 'HTTP 200 OK' : 'Unavailable'}
              </span>
            </div>
            <div className="metric-details">
              <div className="detail-row">
                <span className="detail-label">Service:</span>
                <span className="detail-value">{data?.service || 'atlas-api'}</span>
              </div>
              <div className="detail-row">
                <span className="detail-label">Version:</span>
                <span className="detail-value">{data?.version || '0.1.0'}</span>
              </div>
              <div className="detail-row">
                <span className="detail-label">Endpoint:</span>
                <code className="detail-code">GET /health</code>
              </div>
            </div>
          </div>
        </DashboardCard>

        {/* Database Status */}
        <DashboardCard
          title="PostgreSQL Database"
          icon={<Database size={20} />}
          badge={
            isLoading
              ? 'Checking'
              : isDbConnected
              ? 'Connected'
              : dbStatus === 'not_configured'
              ? 'Not Configured'
              : 'Standby / Offline'
          }
          badgeType={isDbConnected ? 'success' : 'warning'}
        >
          <div className="metric-body">
            <div className="metric-value-row">
              {isDbConnected ? (
                <CheckCircle2 className="text-success" size={24} />
              ) : (
                <AlertTriangle className="text-warning" size={24} />
              )}
              <span className="metric-large-text">
                {isDbConnected ? 'Active' : 'Optional in Phase 1'}
              </span>
            </div>
            <div className="metric-details">
              <div className="detail-row">
                <span className="detail-label">Status:</span>
                <span className="detail-value capitalize">{dbStatus}</span>
              </div>
              <div className="detail-row">
                <span className="detail-label">Message:</span>
                <span className="detail-value font-muted">
                  {data?.database?.message || 'Awaiting connection check'}
                </span>
              </div>
              {data?.database?.latency_ms != null && (
                <div className="detail-row">
                  <span className="detail-label">Query Latency:</span>
                  <span className="detail-value">{data.database.latency_ms} ms</span>
                </div>
              )}
            </div>
          </div>
        </DashboardCard>

        {/* Latency & Environment */}
        <DashboardCard
          title="Environment & Network"
          icon={<Globe size={20} />}
          badge={data?.environment || 'development'}
          badgeType="info"
        >
          <div className="metric-body">
            <div className="metric-value-row">
              <Clock className="text-info" size={24} />
              <span className="metric-large-text">
                {clientLatencyMs !== null ? `${clientLatencyMs} ms` : '—'}
              </span>
            </div>
            <div className="metric-details">
              <div className="detail-row">
                <span className="detail-label">Client Ping:</span>
                <span className="detail-value">
                  {clientLatencyMs !== null ? `${clientLatencyMs} ms round-trip` : 'N/A'}
                </span>
              </div>
              <div className="detail-row">
                <span className="detail-label">Last Checked:</span>
                <span className="detail-value">
                  {lastChecked ? lastChecked.toLocaleTimeString() : 'Never'}
                </span>
              </div>
              <div className="detail-row">
                <span className="detail-label">Server Time:</span>
                <span className="detail-value">
                  {data?.timestamp ? new Date(data.timestamp).toLocaleTimeString() : '—'}
                </span>
              </div>
            </div>
          </div>
        </DashboardCard>
      </div>

      {/* Connection Failure Alert if offline */}
      {error && (
        <div className="alert-card alert-error">
          <div className="alert-header">
            <AlertTriangle size={20} />
            <h4>Backend Service Unreachable</h4>
          </div>
          <p className="alert-message">{error}</p>
          <div className="alert-hint">
            <p><strong>To start the backend locally:</strong></p>
            <pre><code>python -m uvicorn app.main:app --app-dir backend --reload --port 8000</code></pre>
          </div>
        </div>
      )}

      {/* Architecture & Phase 13 DevOps Overview */}
      <div className="info-cards-section">
        <div className="info-card">
          <div className="info-card-header">
            <Layers size={18} className="info-card-icon" />
            <h4>Phase 13 — Production Infrastructure & DevOps Hardening</h4>
          </div>
          <p className="info-card-desc">
            ATLAS operates as a fully hardened modular monolith with environment validation, non-root containers,
            reverse proxy with security headers, liveness/readiness probes, automated backups, and structured logging.
          </p>
          <div className="feature-tags">
            <span className="tag">FastAPI Monolith</span>
            <span className="tag">Non-Root Containers</span>
            <span className="tag">Nginx Reverse Proxy</span>
            <span className="tag">Liveness & Readiness Probes</span>
            <span className="tag">SHA-256 Backups</span>
            <span className="tag">JSON Structured Logging</span>
            <span className="tag">Hardened CI/CD</span>
          </div>
        </div>

        <div className="info-card">
          <div className="info-card-header">
            <ShieldCheck size={18} className="info-card-icon" />
            <h4>Verified Platform Roadmap (Phases 1–13)</h4>
          </div>
          <p className="info-card-desc">
            All 13 foundational phases verified with automated testing, multi-tenancy isolation, enterprise connectors, analytics, and SaaS resource governance.
          </p>
          <div className="roadmap-progress-bar">
            <div className="progress-step step-active">1. Foundation</div>
            <div className="progress-step step-active">2. AI Employees</div>
            <div className="progress-step step-active">3. RAG Knowledge</div>
            <div className="progress-step step-active">4. Tools</div>
            <div className="progress-step step-active">5. Quality</div>
            <div className="progress-step step-active">6. Memory</div>
            <div className="progress-step step-active">7. Workflows</div>
            <div className="progress-step step-active">8. Guardrails</div>
            <div className="progress-step step-active">9. Auth & RBAC</div>
            <div className="progress-step step-active">10. Connectors</div>
            <div className="progress-step step-active">11. Analytics</div>
            <div className="progress-step step-active">12. SaaS Control</div>
            <div className="progress-step step-active">13. DevOps</div>
          </div>
        </div>
      </div>

      {/* Raw Health JSON Viewer */}
      {data && (
        <div className="json-viewer-card">
          <button
            className="json-viewer-toggle"
            onClick={() => setShowRawJson(!showRawJson)}
          >
            <div className="toggle-left">
              <Code2 size={16} />
              <span>Raw Health Response Payload (`GET /health`)</span>
            </div>
            {showRawJson ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
          </button>
          {showRawJson && (
            <div className="json-viewer-body">
              <pre>
                <code>{JSON.stringify(data, null, 2)}</code>
              </pre>
            </div>
          )}
        </div>
      )}
    </div>
  );
};
