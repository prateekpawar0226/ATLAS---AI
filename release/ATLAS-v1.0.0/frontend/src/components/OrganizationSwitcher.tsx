import React, { useState, useRef, useEffect } from 'react';
import { useAuth } from '../auth/AuthContext';
import { Building, ChevronDown, Check, Plus } from 'lucide-react';
import { apiService } from '../services/api';

export const OrganizationSwitcher: React.FC = () => {
  const { currentOrg, organizations, switchOrganization, refreshProfile } = useAuth();
  const [isOpen, setIsOpen] = useState(false);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [newOrgName, setNewOrgName] = useState('');
  const [isCreating, setIsCreating] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const dropdownRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
        setIsOpen(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const handleCreateOrg = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newOrgName.trim()) return;
    setIsCreating(true);
    setError(null);
    try {
      const created = await apiService.createOrganization({ name: newOrgName.trim() });
      await refreshProfile();
      switchOrganization(created.id);
      setShowCreateModal(false);
      setNewOrgName('');
    } catch (err: any) {
      setError(err.message || 'Failed to create organization');
    } finally {
      setIsCreating(false);
    }
  };

  if (!currentOrg) return null;

  return (
    <div className="org-switcher-container" ref={dropdownRef}>
      <button
        type="button"
        className="org-switcher-trigger"
        onClick={() => setIsOpen(!isOpen)}
        title="Switch active organization tenant"
      >
        <div className="org-icon-badge">
          <Building size={14} />
        </div>
        <div className="org-info-text">
          <span className="org-name-label">{currentOrg.organization_name}</span>
          <span className={`org-role-tag role-${currentOrg.role.toLowerCase()}`}>
            {currentOrg.role}
          </span>
        </div>
        <ChevronDown size={14} className={`org-chevron ${isOpen ? 'open' : ''}`} />
      </button>

      {isOpen && (
        <div className="org-dropdown-menu">
          <div className="org-dropdown-header">
            <span>Organizations ({organizations.length})</span>
          </div>

          <div className="org-dropdown-list">
            {organizations.map((org) => {
              const isSelected = org.organization_id === currentOrg.organization_id;
              return (
                <button
                  key={org.organization_id}
                  type="button"
                  className={`org-menu-item ${isSelected ? 'selected' : ''}`}
                  onClick={() => {
                    if (!isSelected) {
                      switchOrganization(org.organization_id);
                    }
                    setIsOpen(false);
                  }}
                >
                  <div className="org-item-left">
                    <Building size={14} className="org-item-icon" />
                    <div className="org-item-details">
                      <span className="org-item-name">{org.organization_name}</span>
                      <span className={`org-item-role role-${org.role.toLowerCase()}`}>
                        {org.role}
                      </span>
                    </div>
                  </div>
                  {isSelected && <Check size={14} className="org-check-icon" />}
                </button>
              );
            })}
          </div>

          <div className="org-dropdown-footer">
            <button
              type="button"
              className="org-create-btn"
              onClick={() => {
                setIsOpen(false);
                setShowCreateModal(true);
              }}
            >
              <Plus size={14} />
              <span>Create New Workspace</span>
            </button>
          </div>
        </div>
      )}

      {/* Create Organization Modal */}
      {showCreateModal && (
        <div className="auth-overlay">
          <div className="auth-modal-card" style={{ maxWidth: '440px' }}>
            <div className="auth-header">
              <div className="auth-logo-badge">
                <Building size={24} />
              </div>
              <h3>New Organization Tenant</h3>
              <p className="auth-subtitle">Create an isolated organization boundary for your digital employees</p>
            </div>

            {error && (
              <div className="auth-error-banner">
                <span>{error}</span>
              </div>
            )}

            <form onSubmit={handleCreateOrg} className="auth-form">
              <div className="auth-field">
                <label>Organization Name</label>
                <div className="auth-input-wrapper">
                  <Building size={16} className="auth-field-icon" />
                  <input
                    type="text"
                    required
                    placeholder="e.g. Apex Global Engineering"
                    value={newOrgName}
                    onChange={(e) => setNewOrgName(e.target.value)}
                  />
                </div>
              </div>

              <div className="auth-actions" style={{ display: 'flex', gap: '8px' }}>
                <button
                  type="button"
                  className="btn btn-secondary"
                  style={{ flex: 1 }}
                  onClick={() => setShowCreateModal(false)}
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={isCreating}
                  className="auth-submit-btn"
                  style={{ flex: 2 }}
                >
                  {isCreating ? 'Creating...' : 'Create & Switch'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
