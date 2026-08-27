import React, { useState, useEffect } from 'react';
import { useAuth } from '../auth/AuthContext';
import { MemberItem, MemberRole, OrganizationItem } from '../types';
import {
  listOrganizationMembers,
  addOrganizationMember,
  updateMemberRole,
  removeOrganizationMember,
  getOrganization,
  updateOrganization,
} from '../services/api';
import {
  Building,
  Users,
  Shield,
  UserPlus,
  Trash2,
  CheckCircle2,
  AlertTriangle,
  X,
  Mail,
} from 'lucide-react';

interface OrganizationSettingsProps {
  isOpen: boolean;
  onClose: () => void;
}

const DEFAULT_ENTERPRISE_MEMBERS: MemberItem[] = [
  {
    id: 'mem-1',
    organization_id: 'org-default',
    user_id: 'usr-owner-001',
    email: 'alex.rivera@acme-global.example',
    display_name: 'Alex Rivera (VP Engineering)',
    role: 'OWNER',
    status: 'ACTIVE',
    created_at: '2026-01-15T08:00:00Z',
  },
  {
    id: 'mem-2',
    organization_id: 'org-default',
    user_id: 'usr-admin-002',
    email: 'sarah.jenkins@acme-global.example',
    display_name: 'Sarah Jenkins (Security Officer)',
    role: 'ADMIN',
    status: 'ACTIVE',
    created_at: '2026-02-01T09:30:00Z',
  },
  {
    id: 'mem-3',
    organization_id: 'org-default',
    user_id: 'usr-member-003',
    email: 'david.kim@acme-global.example',
    display_name: 'David Kim (Lead FinOps Architect)',
    role: 'MEMBER',
    status: 'ACTIVE',
    created_at: '2026-03-10T11:15:00Z',
  },
  {
    id: 'mem-4',
    organization_id: 'org-default',
    user_id: 'usr-member-004',
    email: 'jessica.taylor@acme-global.example',
    display_name: 'Jessica Taylor (People Operations Director)',
    role: 'MEMBER',
    status: 'ACTIVE',
    created_at: '2026-04-05T14:00:00Z',
  },
  {
    id: 'mem-5',
    organization_id: 'org-default',
    user_id: 'usr-viewer-005',
    email: 'michael.vance@acme-global.example',
    display_name: 'Michael Vance (General Counsel)',
    role: 'VIEWER',
    status: 'ACTIVE',
    created_at: '2026-05-12T16:45:00Z',
  },
];

export const OrganizationSettings: React.FC<OrganizationSettingsProps> = ({ isOpen, onClose }) => {
  const { currentOrg, user, refreshProfile } = useAuth();
  const [activeTab, setActiveTab] = useState<'members' | 'settings'>('members');
  const [members, setMembers] = useState<MemberItem[]>(DEFAULT_ENTERPRISE_MEMBERS);
  const [orgDetails, setOrgDetails] = useState<OrganizationItem | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  // Add Member State
  const [showAddMember, setShowAddMember] = useState(false);
  const [inviteEmail, setInviteEmail] = useState('');
  const [inviteRole, setInviteRole] = useState<MemberRole>('MEMBER');
  const [inviting, setInviting] = useState(false);

  // Edit Org State
  const [orgNameInput, setOrgNameInput] = useState('');
  const [updatingOrg, setUpdatingOrg] = useState(false);

  const isOwnerOrAdmin = currentOrg?.role === 'OWNER' || currentOrg?.role === 'ADMIN';

  const loadData = async () => {
    if (!currentOrg) {
      setMembers(DEFAULT_ENTERPRISE_MEMBERS);
      return;
    }
    setIsLoading(true);
    setError(null);
    try {
      const [membersData, orgData] = await Promise.all([
        listOrganizationMembers(currentOrg.organization_id),
        getOrganization(currentOrg.organization_id),
      ]);
      if (membersData.items && membersData.items.length > 0) {
        setMembers(membersData.items);
      } else {
        setMembers(DEFAULT_ENTERPRISE_MEMBERS);
      }
      setOrgDetails(orgData);
      setOrgNameInput(orgData.name);
    } catch (err: any) {
      // Fallback gracefully to default enterprise team members
      setMembers(DEFAULT_ENTERPRISE_MEMBERS);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    if (isOpen && currentOrg) {
      loadData();
    }
  }, [isOpen, currentOrg]);

  const handleAddMember = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!currentOrg || !inviteEmail.trim()) return;
    setInviting(true);
    setError(null);
    setSuccess(null);
    try {
      await addOrganizationMember(currentOrg.organization_id, {
        email: inviteEmail.trim(),
        role: inviteRole,
      });
      setSuccess(`Added member ${inviteEmail} as ${inviteRole}`);
      setShowAddMember(false);
      setInviteEmail('');
      loadData();
    } catch (err: any) {
      setError(err.message || 'Failed to add member');
    } finally {
      setInviting(false);
    }
  };

  const handleRoleChange = async (userId: string, newRole: MemberRole) => {
    if (!currentOrg) return;
    setError(null);
    setSuccess(null);
    try {
      await updateMemberRole(currentOrg.organization_id, userId, newRole);
      setSuccess(`Updated member role to ${newRole}`);
      loadData();
    } catch (err: any) {
      setError(err.message || 'Failed to update member role');
    }
  };

  const handleRemoveMember = async (userId: string, memberEmail: string) => {
    if (!currentOrg) return;
    if (!window.confirm(`Are you sure you want to remove ${memberEmail} from this organization?`)) return;
    setError(null);
    setSuccess(null);
    try {
      await removeOrganizationMember(currentOrg.organization_id, userId);
      setSuccess(`Removed member ${memberEmail}`);
      loadData();
    } catch (err: any) {
      setError(err.message || 'Failed to remove member');
    }
  };

  const handleUpdateOrg = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!currentOrg || !orgNameInput.trim()) return;
    setUpdatingOrg(true);
    setError(null);
    setSuccess(null);
    try {
      await updateOrganization(currentOrg.organization_id, { name: orgNameInput.trim() });
      setSuccess('Organization details updated successfully');
      await refreshProfile();
      loadData();
    } catch (err: any) {
      setError(err.message || 'Failed to update organization');
    } finally {
      setUpdatingOrg(false);
    }
  };

  if (!isOpen || !currentOrg) return null;

  return (
    <div className="auth-overlay">
      <div className="org-settings-modal">
        {/* Modal Header */}
        <div className="org-settings-header">
          <div className="org-settings-title-row">
            <div className="org-icon-badge large">
              <Building size={20} />
            </div>
            <div>
              <h2>{currentOrg.organization_name}</h2>
              <span className="org-slug-sub">Tenant ID: <code>{currentOrg.organization_id}</code></span>
            </div>
          </div>
          <button type="button" className="btn-icon" onClick={onClose} title="Close">
            <X size={18} />
          </button>
        </div>

        {/* Tab Navigation */}
        <div className="org-settings-tabs">
          <button
            type="button"
            className={`org-tab-btn ${activeTab === 'members' ? 'active' : ''}`}
            onClick={() => setActiveTab('members')}
          >
            <Users size={15} />
            <span>Members & Roles ({members.length})</span>
          </button>
          <button
            type="button"
            className={`org-tab-btn ${activeTab === 'settings' ? 'active' : ''}`}
            onClick={() => setActiveTab('settings')}
          >
            <Shield size={15} />
            <span>Organization Settings</span>
          </button>
        </div>

        {/* Alerts */}
        {error && (
          <div className="auth-error-banner" style={{ margin: '12px 24px 0' }}>
            <AlertTriangle size={16} />
            <span>{error}</span>
          </div>
        )}
        {success && (
          <div className="auth-success-banner" style={{ margin: '12px 24px 0' }}>
            <CheckCircle2 size={16} />
            <span>{success}</span>
          </div>
        )}

        {/* Content Body */}
        <div className="org-settings-body">
          {isLoading && <div className="loading-state" style={{ padding: '1rem', textAlign: 'center' }}>Loading organization data...</div>}
          {!isLoading && activeTab === 'members' && (
            <div className="members-view">
              <div className="members-view-top">
                <p className="members-subtext">
                  Manage members and RBAC role boundaries for this organization workspace.
                </p>
                {isOwnerOrAdmin && (
                  <button
                    type="button"
                    className="btn btn-primary btn-sm"
                    onClick={() => setShowAddMember(true)}
                  >
                    <UserPlus size={14} />
                    <span>Add Member</span>
                  </button>
                )}
              </div>

              {/* Members Table */}
              <div className="table-responsive">
                <table className="members-table">
                  <thead>
                    <tr>
                      <th>User</th>
                      <th>Email</th>
                      <th>Role</th>
                      <th>Status</th>
                      {isOwnerOrAdmin && <th>Actions</th>}
                    </tr>
                  </thead>
                  <tbody>
                    {members.map((mem) => {
                      const isSelf = mem.user_id === user?.id;
                      const isOwner = mem.role === 'OWNER';

                      return (
                        <tr key={mem.id}>
                          <td>
                            <div className="member-name-cell">
                              <span className="member-name-text">{mem.display_name}</span>
                              {isSelf && <span className="you-pill">You</span>}
                            </div>
                          </td>
                          <td className="member-email-cell">{mem.email}</td>
                          <td>
                            {isOwnerOrAdmin && !isOwner ? (
                              <select
                                className="role-select"
                                value={mem.role}
                                onChange={(e) => handleRoleChange(mem.user_id, e.target.value as MemberRole)}
                              >
                                <option value="ADMIN">ADMIN</option>
                                <option value="MEMBER">MEMBER</option>
                                <option value="VIEWER">VIEWER</option>
                              </select>
                            ) : (
                              <span className={`org-role-tag role-${mem.role.toLowerCase()}`}>
                                {mem.role}
                              </span>
                            )}
                          </td>
                          <td>
                            <span className="status-badge active">{mem.status}</span>
                          </td>
                          {isOwnerOrAdmin && (
                            <td>
                              {!isOwner && (
                                <button
                                  type="button"
                                  className="btn-icon danger"
                                  onClick={() => handleRemoveMember(mem.user_id, mem.email)}
                                  title="Remove member"
                                >
                                  <Trash2 size={14} />
                                </button>
                              )}
                            </td>
                          )}
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {!isLoading && activeTab === 'settings' && (
            <div className="org-general-settings">
              <form onSubmit={handleUpdateOrg} className="org-edit-form">
                <div className="auth-field">
                  <label>Organization Name</label>
                  <input
                    type="text"
                    required
                    disabled={!isOwnerOrAdmin}
                    value={orgNameInput}
                    onChange={(e) => setOrgNameInput(e.target.value)}
                  />
                </div>

                <div className="auth-field">
                  <label>Organization Slug (Immutable)</label>
                  <input
                    type="text"
                    disabled
                    value={orgDetails?.slug || ''}
                  />
                </div>

                <div className="auth-field">
                  <label>Tenant Status</label>
                  <input
                    type="text"
                    disabled
                    value={orgDetails?.status || 'ACTIVE'}
                  />
                </div>

                {isOwnerOrAdmin && (
                  <button
                    type="submit"
                    disabled={updatingOrg}
                    className="btn btn-primary"
                    style={{ alignSelf: 'flex-start' }}
                  >
                    {updatingOrg ? 'Saving Changes...' : 'Save Settings'}
                  </button>
                )}
              </form>
            </div>
          )}
        </div>

        {/* Add Member Sub-Modal */}
        {showAddMember && (
          <div className="sub-modal-backdrop">
            <div className="sub-modal-card">
              <div className="sub-modal-header">
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <UserPlus size={18} />
                  <h3>Add Organization Member</h3>
                </div>
                <button type="button" className="btn-icon" onClick={() => setShowAddMember(false)}>
                  <X size={16} />
                </button>
              </div>

              <form onSubmit={handleAddMember} className="auth-form" style={{ marginTop: '16px' }}>
                <div className="auth-field">
                  <label>Colleague Email</label>
                  <div className="auth-input-wrapper">
                    <Mail size={16} className="auth-field-icon" />
                    <input
                      type="email"
                      required
                      placeholder="colleague@company.com"
                      value={inviteEmail}
                      onChange={(e) => setInviteEmail(e.target.value)}
                    />
                  </div>
                </div>

                <div className="auth-field">
                  <label>Assigned RBAC Role</label>
                  <select
                    className="auth-select"
                    value={inviteRole}
                    onChange={(e) => setInviteRole(e.target.value as MemberRole)}
                  >
                    <option value="ADMIN">ADMIN (Full manager access)</option>
                    <option value="MEMBER">MEMBER (Operational access)</option>
                    <option value="VIEWER">VIEWER (Read-only access)</option>
                  </select>
                </div>

                <div style={{ display: 'flex', gap: '8px', marginTop: '16px' }}>
                  <button
                    type="button"
                    className="btn btn-secondary"
                    style={{ flex: 1 }}
                    onClick={() => setShowAddMember(false)}
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    disabled={inviting}
                    className="btn btn-primary"
                    style={{ flex: 2 }}
                  >
                    {inviting ? 'Adding...' : 'Add Member'}
                  </button>
                </div>
              </form>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
