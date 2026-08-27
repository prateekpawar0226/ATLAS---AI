import React, { useEffect, useState } from 'react';
import {
  listOrganizationConnectors,
  listEmployeeConnectorPermissions,
  assignEmployeeConnectorPermission,
  updateEmployeeConnectorPermission,
  listConnectorCatalog,
} from '../services/api';
import { useAuth } from '../auth/AuthContext';
import {
  Employee,
  ConnectorConnection,
  EmployeeConnectorPermission,
  ConnectorCatalogItem,
} from '../types';

interface Props {
  employee: Employee;
  isOpen: boolean;
  onClose: () => void;
}

export const EmployeeConnectorModal: React.FC<Props> = ({ employee, isOpen, onClose }) => {
  const { currentOrg } = useAuth();
  const [connections, setConnections] = useState<ConnectorConnection[]>([]);
  const [catalog, setCatalog] = useState<ConnectorCatalogItem[]>([]);
  const [permissions, setPermissions] = useState<EmployeeConnectorPermission[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);

  const orgId = currentOrg?.organization_id || 'default-org';
  const canManage = currentOrg?.role === 'OWNER' || currentOrg?.role === 'ADMIN' || !currentOrg;

  const loadData = async () => {
    if (!orgId || !employee) return;
    setIsLoading(true);
    setError(null);
    try {
      const [connRes, catRes, permRes] = await Promise.all([
        listOrganizationConnectors(orgId),
        listConnectorCatalog(),
        listEmployeeConnectorPermissions(employee.id),
      ]);
      setConnections(connRes.items || []);
      setCatalog(catRes.items || []);
      setPermissions(permRes.items || []);
    } catch (err: any) {
      setError(err.message || 'Failed to load permissions');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    if (isOpen) {
      loadData();
    }
  }, [isOpen, employee, currentOrg]);


  if (!isOpen) return null;

  const handleToggleCapability = async (
    connection: ConnectorConnection,
    capability: string,
    existingPerm?: EmployeeConnectorPermission
  ) => {
    if (!canManage) return;
    setError(null);
    setSuccessMsg(null);
    try {
      if (!existingPerm) {
        // Grant capability
        await assignEmployeeConnectorPermission(employee.id, {
          connector_connection_id: connection.id,
          capability: capability,
          enabled: true,
        });
        setSuccessMsg(`Granted ${capability}`);
      } else if (existingPerm.enabled) {
        // Disable or revoke
        await updateEmployeeConnectorPermission(employee.id, existingPerm.id, false);
        setSuccessMsg(`Disabled ${capability}`);
      } else {
        // Re-enable
        await updateEmployeeConnectorPermission(employee.id, existingPerm.id, true);
        setSuccessMsg(`Enabled ${capability}`);
      }
      await loadData();
    } catch (err: any) {
      setError(err.message || 'Failed to update capability');
    }
  };

  return (
    <div className="modal-backdrop">
      <div className="modal-content glass-panel" style={{ maxWidth: '680px' }}>
        <div className="modal-header">
          <div>
            <h3>Connector Permissions</h3>
            <p style={{ margin: 0, fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
              Configure external system capabilities for <strong>{employee.name}</strong> ({employee.role})
            </p>
          </div>
          <button className="modal-close" onClick={onClose}>✕</button>
        </div>

        {error && (
          <div className="alert alert-error" style={{ margin: '0.75rem 0' }}>
            <span>{error}</span>
            <button className="alert-close" onClick={() => setError(null)}>✕</button>
          </div>
        )}

        {successMsg && (
          <div className="alert alert-success" style={{ margin: '0.75rem 0' }}>
            <span>{successMsg}</span>
            <button className="alert-close" onClick={() => setSuccessMsg(null)}>✕</button>
          </div>
        )}

        <div className="modal-body" style={{ maxHeight: '450px', overflowY: 'auto', padding: '1rem 0' }}>
          {isLoading ? (
            <div style={{ textAlign: 'center', padding: '2rem', color: 'var(--text-secondary)' }}>
              <p>Loading connector permissions...</p>
            </div>
          ) : connections.length === 0 ? (
            <div style={{ textAlign: 'center', padding: '2rem', color: 'var(--text-secondary)' }}>
              <p>No organization connectors configured yet.</p>
              <p>First configure integrations in the Connector Center tab.</p>
            </div>
          ) : (
            connections.map((conn) => {
              const catItem = catalog.find((c) => c.connector_type === conn.connector_type);
              const availableCaps = catItem?.capabilities || [];

              return (
                <div key={conn.id} className="connector-perm-card glass-panel" style={{ marginBottom: '1rem', padding: '1rem' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem' }}>
                    <div>
                      <strong style={{ fontSize: '1rem' }}>{conn.display_name}</strong>
                      <span style={{ marginLeft: '8px', fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
                        ({conn.connector_type})
                      </span>
                    </div>
                    <span className={`status-badge ${conn.status.toLowerCase()}`}>{conn.status}</span>
                  </div>

                  <div className="capability-toggles-grid" style={{ display: 'flex', flexDirection: 'column', gap: '8px', marginTop: '0.75rem' }}>
                    {availableCaps.map((cap) => {
                      const existingPerm = permissions.find(
                        (p) => p.connector_connection_id === conn.id && p.capability === cap
                      );
                      const isGranted = Boolean(existingPerm && existingPerm.enabled);

                      return (
                        <div
                          key={cap}
                          style={{
                            display: 'flex',
                            justifyContent: 'space-between',
                            alignItems: 'center',
                            padding: '8px 12px',
                            background: 'rgba(255, 255, 255, 0.03)',
                            borderRadius: '6px',
                            border: '1px solid rgba(255, 255, 255, 0.06)',
                          }}
                        >
                          <div>
                            <code style={{ fontSize: '0.85rem' }}>{cap}</code>
                          </div>
                          <button
                            type="button"
                            className={`btn btn-xs ${isGranted ? 'btn-success' : 'btn-secondary'}`}
                            onClick={() => handleToggleCapability(conn, cap, existingPerm)}
                            disabled={!canManage || conn.status !== 'CONNECTED'}
                          >
                            {isGranted ? '✓ Authorized' : '+ Grant Access'}
                          </button>
                        </div>
                      );
                    })}
                  </div>
                </div>
              );
            })
          )}
        </div>

        <div className="modal-actions" style={{ display: 'flex', justifyContent: 'flex-end', marginTop: '1rem' }}>
          <button type="button" className="btn btn-secondary" onClick={onClose}>
            Done
          </button>
        </div>
      </div>
    </div>
  );
};
