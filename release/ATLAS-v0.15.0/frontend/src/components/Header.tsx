import React, { useState } from 'react';
import { RefreshCw, Cpu, Users, BarChart2, Layers, ShieldCheck, Settings, LogIn, LogOut, Plug, TrendingUp, CreditCard, Lock } from 'lucide-react';
import { HealthCheckState } from '../types';
import { useAuth } from '../auth/AuthContext';
import { OrganizationSwitcher } from './OrganizationSwitcher';
import { OrganizationSettings } from './OrganizationSettings';
import { AuthModal } from './AuthModal';

interface HeaderProps {
  state: HealthCheckState;
  onRefresh: () => void;
  currentView?: 'workspace' | 'tasks' | 'safety' | 'privacy' | 'connectors' | 'analytics' | 'saas' | 'observability' | 'system';
  onViewChange?: (view: 'workspace' | 'tasks' | 'safety' | 'privacy' | 'connectors' | 'analytics' | 'saas' | 'observability' | 'system') => void;
}

export const Header: React.FC<HeaderProps> = ({
  state,
  onRefresh,
  currentView = 'workspace',
  onViewChange,
}) => {
  const { user, isAuthenticated, logout } = useAuth();
  const [showOrgSettings, setShowOrgSettings] = useState(false);
  const [showAuthModal, setShowAuthModal] = useState(false);
  const isOnline = !!state.data && !state.error;

  return (
    <header className="atlas-header">
      <div className="header-container">
        <div className="brand-section">
          <div className="logo-icon-wrapper">
            <Cpu className="brand-icon" size={24} />
          </div>
          <div>
            <div className="brand-title-row">
              <h1 className="brand-title">ATLAS</h1>
              <span className="badge-phase">Phase 14 Security & Compliance</span>
            </div>
            <p className="brand-subtitle">AI Employee Operating System</p>
          </div>
        </div>

        {/* View Mode Navigation Switcher */}
        {onViewChange && (
          <div className="header-nav-switch">
            <button
              className={`nav-switch-btn ${currentView === 'workspace' ? 'active' : ''}`}
              onClick={() => onViewChange('workspace')}
            >
              <Users size={15} />
              <span>AI Employees</span>
            </button>
            <button
              className={`nav-switch-btn ${currentView === 'tasks' ? 'active' : ''}`}
              onClick={() => onViewChange('tasks')}
            >
              <Layers size={15} />
              <span>Task Center</span>
            </button>
            <button
              className={`nav-switch-btn ${currentView === 'safety' ? 'active' : ''}`}
              onClick={() => onViewChange('safety')}
            >
              <ShieldCheck size={15} />
              <span>Security & Safety</span>
            </button>
            <button
              className={`nav-switch-btn ${currentView === 'privacy' ? 'active' : ''}`}
              onClick={() => onViewChange('privacy')}
            >
              <Lock size={15} />
              <span>Privacy Center</span>
            </button>
            <button
              className={`nav-switch-btn ${currentView === 'connectors' ? 'active' : ''}`}
              onClick={() => onViewChange('connectors')}
            >
              <Plug size={15} />
              <span>Connectors</span>
            </button>
            <button
              className={`nav-switch-btn ${currentView === 'analytics' ? 'active' : ''}`}
              onClick={() => onViewChange('analytics')}
            >
              <TrendingUp size={15} />
              <span>Analytics</span>
            </button>
            <button
              className={`nav-switch-btn ${currentView === 'saas' ? 'active' : ''}`}
              onClick={() => onViewChange('saas')}
            >
              <CreditCard size={15} />
              <span>Plans & Quotas</span>
            </button>
            <button
              className={`nav-switch-btn ${currentView === 'observability' ? 'active' : ''}`}
              onClick={() => onViewChange('observability')}
            >
              <BarChart2 size={15} />
              <span>Observability</span>
            </button>
          </div>
        )}



        <div className="header-actions">
          {/* Multi-Tenant Organization Switcher */}
          {isAuthenticated && <OrganizationSwitcher />}

          {isAuthenticated ? (
            <div className="user-profile-controls">
              <button
                type="button"
                className="btn-header-icon"
                onClick={() => setShowOrgSettings(true)}
                title="Organization & Member Settings"
              >
                <Settings size={16} />
              </button>

              <div className="user-avatar-pill" title={user?.email}>
                <span className="user-initial">{user?.display_name?.charAt(0).toUpperCase() || 'U'}</span>
                <span className="user-name-label">{user?.display_name}</span>
              </div>

              <button
                type="button"
                className="btn-header-icon danger"
                onClick={logout}
                title="Sign Out"
              >
                <LogOut size={16} />
              </button>
            </div>
          ) : (
            <button
              type="button"
              className="btn btn-primary btn-sm"
              onClick={() => setShowAuthModal(true)}
            >
              <LogIn size={15} />
              <span>Sign In</span>
            </button>
          )}

          <div className="status-pill" data-status={isOnline ? 'online' : state.isLoading ? 'loading' : 'offline'}>
            <span className="status-indicator-dot" />
            <span className="status-pill-text">
              {state.isLoading
                ? 'Connecting...'
                : isOnline
                ? 'Backend Operational'
                : 'Backend Offline'}
            </span>
          </div>

          <button
            id="refresh-health-btn"
            className="btn-refresh"
            onClick={onRefresh}
            disabled={state.isLoading}
            title="Refresh System Status"
          >
            <RefreshCw className={state.isLoading ? 'spin-animation' : ''} size={16} />
            <span>Check Status</span>
          </button>
        </div>
      </div>

      {showOrgSettings && (
        <OrganizationSettings
          isOpen={showOrgSettings}
          onClose={() => setShowOrgSettings(false)}
        />
      )}

      {showAuthModal && (
        <AuthModal
          isOpen={showAuthModal}
          onClose={() => setShowAuthModal(false)}
        />
      )}
    </header>
  );
};
