import React, { useEffect, useState } from 'react';
import {
  listConnectorCatalog,
  listOrganizationConnectors,
  createOrganizationConnector,
  disconnectOrganizationConnector,
  healthCheckOrganizationConnector,
  deleteOrganizationConnector,
  listConnectorAuditLogs,
} from '../services/api';
import { useAuth } from '../auth/AuthContext';
import {
  ConnectorCatalogItem,
  ConnectorConnection,
  ConnectorAuditEvent,
} from '../types';

export const ConnectorCenter: React.FC = () => {
  const { currentOrg } = useAuth();
  const [activeTab, setActiveTab] = useState<'catalog' | 'connections' | 'audit'>('catalog');
  const [catalog, setCatalog] = useState<ConnectorCatalogItem[]>([]);
  const [connections, setConnections] = useState<ConnectorConnection[]>([]);
  const [auditLogs, setAuditLogs] = useState<ConnectorAuditEvent[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);

  // Connect Modal state
  const [isConnectModalOpen, setIsConnectModalOpen] = useState(false);
  const [selectedConnectorType, setSelectedConnectorType] = useState<string>('google_drive');
  const [displayName, setDisplayName] = useState('');
  const [externalAccountId, setExternalAccountId] = useState('');
  const [accessToken, setAccessToken] = useState('');
  const [healthCheckingId, setHealthCheckingId] = useState<string | null>(null);

  const orgId = currentOrg?.organization_id || 'default-org';
  const canManage = currentOrg?.role === 'OWNER' || currentOrg?.role === 'ADMIN' || !currentOrg;

  const fetchData = async () => {
    if (!orgId) return;
    setIsLoading(true);
    setError(null);
    try {
      const [catRes, connRes, auditRes] = await Promise.all([
        listConnectorCatalog(),
        listOrganizationConnectors(orgId),
        listConnectorAuditLogs(orgId),
      ]);
      setCatalog(catRes.items || []);
      setConnections(connRes.items || []);
      setAuditLogs(auditRes.items || []);
    } catch (err: any) {
      setError(err.message || 'Failed to load connector data');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, [currentOrg]);


  const handleOpenConnect = (connectorType: string) => {
    setSelectedConnectorType(connectorType);
    setDisplayName(`${connectorType.replace('_', ' ').toUpperCase()} Workspace`);
    setExternalAccountId(`team@${connectorType}.company.com`);
    setAccessToken(`mock_token_${connectorType}_demo`);
    setIsConnectModalOpen(true);
  };

  const handleCreateConnection = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!orgId) return;
    setIsLoading(true);
    setError(null);
    try {
      await createOrganizationConnector(orgId, {
        connector_type: selectedConnectorType,
        display_name: displayName,
        external_account_id: externalAccountId,
        credentials: {
          access_token: accessToken || `mock_${selectedConnectorType}_token`,
          refresh_token: `mock_${selectedConnectorType}_refresh`,
          expires_in: 3600,
        },
      });
      setSuccessMessage(`Successfully connected ${displayName}!`);
      setIsConnectModalOpen(false);
      await fetchData();
      setActiveTab('connections');
    } catch (err: any) {
      setError(err.message || 'Failed to connect external system');
    } finally {
      setIsLoading(false);
    }
  };

  const handleHealthCheck = async (connId: string) => {
    if (!orgId) return;
    setHealthCheckingId(connId);
    try {
      const res = await healthCheckOrganizationConnector(orgId, connId);
      setSuccessMessage(`Health Check OK: ${res.message} (${res.latency_ms}ms)`);
      await fetchData();
    } catch (err: any) {
      setError(err.message || 'Health check failed');
    } finally {
      setHealthCheckingId(null);
    }
  };

  const handleDisconnect = async (connId: string) => {
    if (!orgId || !confirm('Are you sure you want to disconnect this integration?')) return;
    try {
      await disconnectOrganizationConnector(orgId, connId);
      setSuccessMessage('Integration disconnected.');
      await fetchData();
    } catch (err: any) {
      setError(err.message || 'Failed to disconnect');
    }
  };

  const handleDelete = async (connId: string) => {
    if (!orgId || !confirm('Permanently remove this connector connection and all assigned employee permissions?')) return;
    try {
      await deleteOrganizationConnector(orgId, connId);
      setSuccessMessage('Connector connection removed.');
      await fetchData();
    } catch (err: any) {
      setError(err.message || 'Failed to delete connector');
    }
  };

  const getConnectorIcon = (type: string) => {
    switch (type) {
      case 'google_drive':
        return '📁';
      case 'slack':
        return '💬';
      case 'microsoft_graph':
        return '🏢';
      case 'calendar':
        return '📅';
      default:
        return '🔌';
    }
  };

  return (
    <div className="connector-center-container">
      <div className="connector-header">
        <div className="connector-title-section">
          <h2>Enterprise Integrations & Connectors</h2>
          <p className="connector-subtitle">
            Securely connect AI Employees to business systems with encrypted credentials, capability permissions, and prompt-injection-safe guardrails.
          </p>
        </div>
        <div className="connector-nav-tabs">
          <button
            className={`tab-btn ${activeTab === 'catalog' ? 'active' : ''}`}
            onClick={() => setActiveTab('catalog')}
          >
            Integrations Catalog ({catalog.length})
          </button>
          <button
            className={`tab-btn ${activeTab === 'connections' ? 'active' : ''}`}
            onClick={() => setActiveTab('connections')}
          >
            Organization Connections ({connections.length})
          </button>
          <button
            className={`tab-btn ${activeTab === 'audit' ? 'active' : ''}`}
            onClick={() => setActiveTab('audit')}
          >
            Audit Trail ({auditLogs.length})
          </button>
        </div>
      </div>

      {error && (
        <div className="alert alert-error" style={{ margin: '1rem 0' }}>
          <span>{error}</span>
          <button className="alert-close" onClick={() => setError(null)}>✕</button>
        </div>
      )}

      {successMessage && (
        <div className="alert alert-success" style={{ margin: '1rem 0' }}>
          <span>{successMessage}</span>
          <button className="alert-close" onClick={() => setSuccessMessage(null)}>✕</button>
        </div>
      )}

      {/* ────────────────────────────────────────────────────────── */}
      {/* 1. Catalog Tab */}
      {/* ────────────────────────────────────────────────────────── */}
      {activeTab === 'catalog' && (
        <div className="catalog-grid">
          {catalog.map((item) => {
            const isConnected = connections.some(
              (c) => c.connector_type === item.connector_type && c.status === 'CONNECTED'
            );
            return (
              <div key={item.connector_type} className="connector-card glass-panel">
                <div className="connector-card-header">
                  <div className="connector-card-icon">{getConnectorIcon(item.connector_type)}</div>
                  <div>
                    <h3 className="connector-card-title">{item.display_name}</h3>
                    <span className="connector-type-slug">{item.connector_type}</span>
                  </div>
                  {isConnected && <span className="status-badge connected">Connected</span>}
                </div>

                <div className="connector-capabilities-section">
                  <h4>Available Capabilities:</h4>
                  <div className="capability-tag-list">
                    {item.capabilities.map((cap) => (
                      <span key={cap} className="capability-tag">
                        {cap}
                      </span>
                    ))}
                  </div>
                </div>

                <div className="connector-card-actions">
                  <button
                    className="btn btn-primary btn-block"
                    onClick={() => handleOpenConnect(item.connector_type)}
                    disabled={!canManage}
                  >
                    {isConnected ? 'Add Another Connection' : 'Connect Integration'}
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      )}

      {/* ────────────────────────────────────────────────────────── */}
      {/* 2. Connections Tab */}
      {/* ────────────────────────────────────────────────────────── */}
      {activeTab === 'connections' && (
        <div className="connections-view">
          {connections.length === 0 ? (
            <div className="empty-state glass-panel">
              <div className="empty-icon">🔌</div>
              <h3>No integrations connected</h3>
              <p>Connect Google Drive, Slack, Microsoft 365, or Calendar to grant AI Employees secure access.</p>
              <button className="btn btn-primary" onClick={() => setActiveTab('catalog')}>
                Browse Catalog
              </button>
            </div>
          ) : (
            <div className="table-responsive glass-panel">
              <table className="custom-table">
                <thead>
                  <tr>
                    <th>Integration</th>
                    <th>Display Name</th>
                    <th>Account / Workspace</th>
                    <th>Status</th>
                    <th>Last Health Check</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {connections.map((conn) => (
                    <tr key={conn.id}>
                      <td>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                          <span style={{ fontSize: '1.25rem' }}>{getConnectorIcon(conn.connector_type)}</span>
                          <strong>{conn.connector_type}</strong>
                        </div>
                      </td>
                      <td>{conn.display_name}</td>
                      <td><code>{conn.external_account_id || 'N/A'}</code></td>
                      <td>
                        <span className={`status-badge ${conn.status.toLowerCase()}`}>
                          {conn.status}
                        </span>
                      </td>
                      <td>
                        {conn.last_health_check_at ? (
                          <div style={{ fontSize: '0.85rem' }}>
                            <div>{new Date(conn.last_health_check_at).toLocaleTimeString()}</div>
                            {conn.health_details?.latency_ms && (
                              <small style={{ color: 'var(--text-secondary)' }}>
                                {conn.health_details.latency_ms}ms
                              </small>
                            )}
                          </div>
                        ) : (
                          'Never'
                        )}
                      </td>
                      <td>
                        <div className="action-buttons-group">
                          <button
                            className="btn btn-sm btn-secondary"
                            onClick={() => handleHealthCheck(conn.id)}
                            disabled={healthCheckingId === conn.id}
                            title="Run connectivity and authorization check"
                          >
                            {healthCheckingId === conn.id ? 'Checking...' : '⚡ Check'}
                          </button>
                          {conn.status === 'CONNECTED' && canManage && (
                            <button
                              className="btn btn-sm btn-warning"
                              onClick={() => handleDisconnect(conn.id)}
                              title="Disconnect connection"
                            >
                              Disconnect
                            </button>
                          )}
                          {canManage && (
                            <button
                              className="btn btn-sm btn-danger"
                              onClick={() => handleDelete(conn.id)}
                              title="Remove connection"
                            >
                              Delete
                            </button>
                          )}
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      {/* ────────────────────────────────────────────────────────── */}
      {/* 3. Audit Trail Tab */}
      {/* ────────────────────────────────────────────────────────── */}
      {activeTab === 'audit' && (
        <div className="audit-view glass-panel">
          <h3>Connector Security & Data Access Logs</h3>
          <p style={{ color: 'var(--text-secondary)', marginBottom: '1rem' }}>
            Immutable, secret-sanitized trail of all external capability executions and queries.
          </p>

          {auditLogs.length === 0 ? (
            <p style={{ textAlign: 'center', color: 'var(--text-secondary)', padding: '2rem' }}>
              No connector audit events recorded yet.
            </p>
          ) : (
            <div className="table-responsive">
              <table className="custom-table">
                <thead>
                  <tr>
                    <th>Timestamp</th>
                    <th>Type</th>
                    <th>Capability</th>
                    <th>Action</th>
                    <th>Status</th>
                    <th>Latency</th>
                    <th>Sanitized Details</th>
                  </tr>
                </thead>
                <tbody>
                  {auditLogs.map((log) => (
                    <tr key={log.id}>
                      <td>{new Date(log.created_at).toLocaleString()}</td>
                      <td>
                        <span style={{ marginRight: '4px' }}>{getConnectorIcon(log.connector_type)}</span>
                        {log.connector_type}
                      </td>
                      <td><code>{log.capability}</code></td>
                      <td><span className="badge badge-neutral">{log.action}</span></td>
                      <td>
                        <span className={`status-badge ${log.status === 'SUCCESS' ? 'connected' : 'error'}`}>
                          {log.status}
                        </span>
                      </td>
                      <td>{log.latency_ms ? `${log.latency_ms}ms` : '—'}</td>
                      <td>
                        <pre style={{ margin: 0, fontSize: '0.75rem', maxWidth: '300px', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                          {JSON.stringify(log.sanitized_details || {})}
                        </pre>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      {/* ────────────────────────────────────────────────────────── */}
      {/* Connect Integration Modal */}
      {/* ────────────────────────────────────────────────────────── */}
      {isConnectModalOpen && (
        <div className="modal-backdrop">
          <div className="modal-content glass-panel" style={{ maxWidth: '540px' }}>
            <div className="modal-header">
              <h3>Connect {selectedConnectorType.replace('_', ' ').toUpperCase()}</h3>
              <button className="modal-close" onClick={() => setIsConnectModalOpen(false)}>✕</button>
            </div>

            <form onSubmit={handleCreateConnection}>
              <div className="form-group">
                <label>Display Name</label>
                <input
                  type="text"
                  className="form-control"
                  value={displayName}
                  onChange={(e) => setDisplayName(e.target.value)}
                  required
                />
              </div>

              <div className="form-group">
                <label>External Account ID / Email / Workspace</label>
                <input
                  type="text"
                  className="form-control"
                  value={externalAccountId}
                  onChange={(e) => setExternalAccountId(e.target.value)}
                  placeholder="e.g. workspace@company.com"
                />
              </div>

              <div className="form-group">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '4px' }}>
                  <label style={{ margin: 0 }}>Access Token (Encrypted at Rest)</label>
                  <button
                    type="button"
                    className="btn btn-xs btn-secondary"
                    onClick={() => setAccessToken(`mock_${selectedConnectorType}_access_key_demo`)}
                  >
                    Use Mock Credential
                  </button>
                </div>
                <input
                  type="password"
                  className="form-control"
                  value={accessToken}
                  onChange={(e) => setAccessToken(e.target.value)}
                  placeholder="Paste OAuth access token or leave for mock adapter"
                />
                <small style={{ color: 'var(--text-secondary)', display: 'block', marginTop: '4px' }}>
                  🔒 Credentials are symmetrically encrypted with Fernet AES before storage. Plaintext keys are never stored or logged.
                </small>
              </div>

              <div className="modal-actions" style={{ display: 'flex', justifyContent: 'flex-end', gap: '8px', marginTop: '1.5rem' }}>
                <button type="button" className="btn btn-secondary" onClick={() => setIsConnectModalOpen(false)}>
                  Cancel
                </button>
                <button type="submit" className="btn btn-primary" disabled={isLoading}>
                  {isLoading ? 'Connecting...' : 'Authorize & Connect'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
