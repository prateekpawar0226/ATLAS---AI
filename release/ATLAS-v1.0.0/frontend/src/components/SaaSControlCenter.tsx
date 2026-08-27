import React, { useState, useEffect } from 'react';
import {
  PlanCatalogResponse,
  OrganizationPlanAssignmentData,
  EntitlementsResponse,
  QuotaSummaryResponse,
  SaaSAuditEventItem,
} from '../types';
import {
  getSaaSCatalogPlans,
  getOrganizationPlan,
  getOrganizationEntitlements,
  getOrganizationQuotas,
  listSaaSAuditEvents,
  selectPlan,
} from '../services/api';

type TabType = 'quotas' | 'plans' | 'entitlements' | 'audit';

export const SaaSControlCenter: React.FC = () => {
  const [activeTab, setActiveTab] = useState<TabType>('quotas');
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  const [assignment, setAssignment] = useState<OrganizationPlanAssignmentData | null>(null);
  const [quotas, setQuotas] = useState<QuotaSummaryResponse | null>(null);
  const [catalog, setCatalog] = useState<PlanCatalogResponse | null>(null);
  const [entitlements, setEntitlements] = useState<EntitlementsResponse | null>(null);
  const [auditEvents, setAuditEvents] = useState<SaaSAuditEventItem[]>([]);

  // Upgrade Modal State
  const [showUpgradeModal, setShowUpgradeModal] = useState<boolean>(false);
  const [selectedPlanCode, setSelectedPlanCode] = useState<string>('');
  const [isUpdatingPlan, setIsUpdatingPlan] = useState<boolean>(false);

  useEffect(() => {
    fetchSaaSData();
  }, [activeTab]);

  const fetchSaaSData = async () => {
    setLoading(true);
    setError(null);
    try {
      const [assignData, quotaData, catalogData] = await Promise.all([
        getOrganizationPlan(),
        getOrganizationQuotas(),
        getSaaSCatalogPlans(),
      ]);
      setAssignment(assignData);
      setQuotas(quotaData);
      setCatalog(catalogData);

      if (activeTab === 'entitlements') {
        const entData = await getOrganizationEntitlements();
        setEntitlements(entData);
      } else if (activeTab === 'audit') {
        const auditData = await listSaaSAuditEvents(50);
        setAuditEvents(auditData.items);
      }
    } catch (err: any) {
      setError(err.message || 'Failed to load SaaS Control Plane telemetry.');
    } finally {
      setLoading(false);
    }
  };

  const handlePlanSelect = async (planCode: string) => {
    setSelectedPlanCode(planCode);
    setShowUpgradeModal(true);
  };

  const confirmPlanChange = async () => {
    if (!selectedPlanCode) return;
    setIsUpdatingPlan(true);
    try {
      const updated = await selectPlan(selectedPlanCode, 'ACTIVE');
      setAssignment(updated);
      setShowUpgradeModal(false);
      await fetchSaaSData();
    } catch (err: any) {
      alert(`Failed to update plan: ${err.message}`);
    } finally {
      setIsUpdatingPlan(false);
    }
  };

  const getMeterColorClass = (state: string, percentage: number) => {
    if (state === 'BLOCKED' || state === 'EXHAUSTED' || percentage >= 100) return 'meter-danger';
    if (state === 'WARNING' || percentage >= 80) return 'meter-warning';
    return 'meter-success';
  };

  const getStatusBadgeClass = (status: string) => {
    switch (status) {
      case 'ACTIVE':
        return 'badge-active';
      case 'TRIAL':
        return 'badge-trial';
      case 'SUSPENDED':
        return 'badge-suspended';
      case 'GRACE':
        return 'badge-grace';
      default:
        return 'badge-neutral';
    }
  };

  return (
    <div className="saas-control-container">
      {/* Header Bar */}
      <div className="saas-header">
        <div className="saas-title-group">
          <h1 className="saas-title">
            <span className="saas-icon">💳</span> SaaS Control Plane & Usage Governance
          </h1>
          <p className="saas-subtitle">
            Manage organization plan tiers, monitor active quota consumption, track capability entitlements, and audit commercial governance.
          </p>
        </div>

        <div className="saas-header-actions">
          <button className="action-btn btn-refresh" onClick={fetchSaaSData} title="Refresh telemetry">
            🔄 Refresh
          </button>
        </div>
      </div>

      {/* Active Plan Banner Card */}
      {assignment && (
        <div className="active-plan-banner">
          <div className="plan-banner-left">
            <div className="plan-title-row">
              <h2 className="plan-name">{assignment.plan_name}</h2>
              <span className="badge-plan-code">{assignment.plan_code}</span>
              <span className={`badge-plan-status ${getStatusBadgeClass(assignment.status)}`}>
                {assignment.status}
              </span>
              <span className="badge-plan-version">v{assignment.plan_version}</span>
            </div>
            <p className="plan-banner-desc">
              {assignment.status === 'TRIAL' && assignment.trial_ends_at ? (
                <span>
                  ⏳ Trial active until{' '}
                  <strong>{new Date(assignment.trial_ends_at).toLocaleDateString()}</strong>. Commercial billing will be enabled in a future release.
                </span>
              ) : (
                <span>Organization assigned to <strong>{assignment.plan_name}</strong> tier.</span>
              )}
            </p>
          </div>

          <div className="plan-banner-right">
            <button className="btn-upgrade-cta" onClick={() => handlePlanSelect(assignment.plan_code)}>
              ✨ Change Plan / Upgrade
            </button>
          </div>
        </div>
      )}

      {/* Navigation Sub-Tabs */}
      <div className="saas-nav-tabs">
        <button
          className={`tab-btn ${activeTab === 'quotas' ? 'active' : ''}`}
          onClick={() => setActiveTab('quotas')}
        >
          Quota Consumption
        </button>
        <button
          className={`tab-btn ${activeTab === 'plans' ? 'active' : ''}`}
          onClick={() => setActiveTab('plans')}
        >
          Plan Tiers & Comparison
        </button>
        <button
          className={`tab-btn ${activeTab === 'entitlements' ? 'active' : ''}`}
          onClick={() => setActiveTab('entitlements')}
        >
          Feature Entitlements
        </button>
        <button
          className={`tab-btn ${activeTab === 'audit' ? 'active' : ''}`}
          onClick={() => setActiveTab('audit')}
        >
          SaaS Audit Trail
        </button>
      </div>

      {/* Main Content Body */}
      <div className="saas-content-body">
        {loading ? (
          <div className="saas-loading-spinner">
            <div className="spinner"></div>
            <p>Loading SaaS governance records...</p>
          </div>
        ) : error ? (
          <div className="saas-error-banner">
            <span>⚠️ {error}</span>
            <button className="btn-retry" onClick={fetchSaaSData}>
              Retry
            </button>
          </div>
        ) : (
          <>
            {/* 1. Quota Consumption Tab */}
            {activeTab === 'quotas' && quotas && (
              <div className="tab-pane quotas-pane">
                <div className="quotas-grid">
                  {quotas.quota_meters.map((meter) => {
                    const colorClass = getMeterColorClass(meter.state, meter.percentage_used);
                    return (
                      <div key={meter.metric} className={`quota-card ${colorClass}`}>
                        <div className="quota-card-header">
                          <span className="quota-metric-name">
                            {meter.metric.replace(/_/g, ' ').toUpperCase()}
                          </span>
                          <span className={`badge-quota-state ${meter.state.toLowerCase()}`}>
                            {meter.state}
                          </span>
                        </div>

                        <div className="quota-card-numbers">
                          <span className="quota-used">
                            {meter.used.toLocaleString()}
                          </span>
                          <span className="quota-limit">
                            / {meter.limit < 0 ? 'UNLIMITED' : meter.limit.toLocaleString()}
                          </span>
                        </div>

                        {/* Progress Meter Bar */}
                        <div className="quota-progress-track">
                          <div
                            className={`quota-progress-fill ${colorClass}`}
                            style={{
                              width: meter.limit < 0 ? '5%' : `${Math.min(100, Math.max(0, meter.percentage_used))}%`,
                            }}
                          ></div>
                        </div>

                        <div className="quota-card-footer">
                          <span className="quota-pct">
                            {meter.limit < 0 ? 'Unlimited' : `${meter.percentage_used}% used`}
                          </span>
                          <span className="quota-period">{meter.period}</span>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
            )}

            {/* 2. Plan Comparison Tab */}
            {activeTab === 'plans' && catalog && (
              <div className="tab-pane plans-pane">
                <div className="pricing-notice-banner">
                  <span className="notice-icon">ℹ️</span>
                  <span>
                    <strong>Development Tier Preview:</strong> Commercial pricing is not configured. Payment integration will be introduced in a future release.
                  </span>
                </div>

                <div className="plans-catalog-grid">
                  {catalog.plans.map((p) => {
                    const isCurrent = assignment?.plan_code === p.code;
                    return (
                      <div key={p.id} className={`plan-catalog-card ${isCurrent ? 'current-plan' : ''}`}>
                        {isCurrent && <div className="current-badge">CURRENT PLAN</div>}
                        <h3 className="catalog-plan-name">{p.name}</h3>
                        <span className="catalog-plan-code">{p.code}</span>
                        <p className="catalog-plan-desc">{p.description}</p>

                        <div className="plan-features-list">
                          <div className="plan-feature-item">
                            <span className="feature-label">AI Employees:</span>
                            <span className="feature-val">
                              {p.entitlements.AI_EMPLOYEES === 'UNLIMITED' ? 'Unlimited' : p.entitlements.AI_EMPLOYEES}
                            </span>
                          </div>
                          <div className="plan-feature-item">
                            <span className="feature-label">Members / Users:</span>
                            <span className="feature-val">
                              {p.entitlements.USERS === 'UNLIMITED' ? 'Unlimited' : p.entitlements.USERS}
                            </span>
                          </div>
                          <div className="plan-feature-item">
                            <span className="feature-label">Task Executions:</span>
                            <span className="feature-val">
                              {p.entitlements.TASK_EXECUTIONS === 'UNLIMITED' ? 'Unlimited' : `${p.entitlements.TASK_EXECUTIONS} / mo`}
                            </span>
                          </div>
                          <div className="plan-feature-item">
                            <span className="feature-label">Connectors:</span>
                            <span className="feature-val">{p.entitlements.CONNECTORS ? '✅ Enabled' : '❌ Disabled'}</span>
                          </div>
                          <div className="plan-feature-item">
                            <span className="feature-label">Advanced Analytics:</span>
                            <span className="feature-val">{p.entitlements.ADVANCED_ANALYTICS ? '✅ Included' : '❌ Disabled'}</span>
                          </div>
                          <div className="plan-feature-item">
                            <span className="feature-label">Human Review Queue:</span>
                            <span className="feature-val">{p.entitlements.HUMAN_APPROVAL ? '✅ Supported' : '❌ Disabled'}</span>
                          </div>
                        </div>

                        <button
                          className={`btn-select-tier ${isCurrent ? 'disabled' : ''}`}
                          onClick={() => handlePlanSelect(p.code)}
                          disabled={isCurrent}
                        >
                          {isCurrent ? 'Active Plan' : `Switch to ${p.name}`}
                        </button>
                      </div>
                    );
                  })}
                </div>
              </div>
            )}

            {/* 3. Feature Entitlements Tab */}
            {activeTab === 'entitlements' && entitlements && (
              <div className="tab-pane entitlements-pane">
                <div className="table-responsive">
                  <table className="saas-table">
                    <thead>
                      <tr>
                        <th>Capability Key</th>
                        <th>Type</th>
                        <th>Allocation / Status</th>
                        <th>Entitlement State</th>
                      </tr>
                    </thead>
                    <tbody>
                      {Object.entries(entitlements.entitlements).map(([key, val]) => {
                        const isBool = typeof val === 'boolean';
                        const isUnlimited = val === 'UNLIMITED' || val === -1;
                        return (
                          <tr key={key}>
                            <td className="font-mono font-weight-medium">{key}</td>
                            <td>{isBool ? 'BOOLEAN' : isUnlimited ? 'UNLIMITED' : 'NUMERIC_LIMIT'}</td>
                            <td>
                              {isBool
                                ? val ? 'Enabled' : 'Disabled'
                                : isUnlimited ? 'Unlimited' : val.toLocaleString()}
                            </td>
                            <td>
                              {val === true || isUnlimited || (typeof val === 'number' && val > 0) ? (
                                <span className="badge-entitled">AVAILABLE</span>
                              ) : (
                                <span className="badge-restricted">RESTRICTED</span>
                              )}
                            </td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </div>
              </div>
            )}

            {/* 4. SaaS Audit Trail Tab */}
            {activeTab === 'audit' && (
              <div className="tab-pane audit-pane">
                <div className="table-responsive">
                  <table className="saas-table">
                    <thead>
                      <tr>
                        <th>Timestamp (UTC)</th>
                        <th>Event Type</th>
                        <th>Action</th>
                        <th>Details</th>
                      </tr>
                    </thead>
                    <tbody>
                      {auditEvents.map((ev) => (
                        <tr key={ev.id}>
                          <td>{new Date(ev.created_at).toLocaleString()}</td>
                          <td>
                            <span className="badge-audit-event">{ev.event_type}</span>
                          </td>
                          <td className="font-weight-medium">{ev.action}</td>
                          <td>
                            <pre className="audit-json-snippet">{JSON.stringify(ev.details, null, 2)}</pre>
                          </td>
                        </tr>
                      ))}
                      {auditEvents.length === 0 && (
                        <tr>
                          <td colSpan={4} className="text-center text-muted">
                            No SaaS audit events recorded yet.
                          </td>
                        </tr>
                      )}
                    </tbody>
                  </table>
                </div>
              </div>
            )}
          </>
        )}
      </div>

      {/* Upgrade CTA / Plan Change Modal */}
      {showUpgradeModal && (
        <div className="modal-backdrop">
          <div className="modal-dialog">
            <h3>Plan Selection & Commercial Billing Notice</h3>
            <p className="modal-subtext">
              You selected the <strong>{selectedPlanCode}</strong> tier.
            </p>

            <div className="notice-banner modal-notice">
              <span>
                💳 <strong>Billing Notice:</strong> Stripe / payment gateway processing is intentionally not configured in this release.
                In development mode, you can immediately switch your organization to the <strong>{selectedPlanCode}</strong> plan without charges.
              </span>
            </div>

            <div className="modal-actions">
              <button className="btn-cancel" onClick={() => setShowUpgradeModal(false)} disabled={isUpdatingPlan}>
                Cancel
              </button>
              <button className="btn-save" onClick={confirmPlanChange} disabled={isUpdatingPlan}>
                {isUpdatingPlan ? 'Applying Plan...' : `Confirm ${selectedPlanCode} Tier`}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
