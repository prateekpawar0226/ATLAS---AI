import React, { useState } from 'react';
import { useAuth } from '../auth/AuthContext';
import { Shield, Key, Mail, User, Building, ArrowRight, Sparkles } from 'lucide-react';

interface AuthModalProps {
  isOpen: boolean;
  onClose?: () => void;
}

export const AuthModal: React.FC<AuthModalProps> = ({ isOpen, onClose }) => {
  const { login, register, isLoading } = useAuth();
  const [mode, setMode] = useState<'login' | 'register'>('login');

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [displayName, setDisplayName] = useState('');
  const [orgName, setOrgName] = useState('');
  const [error, setError] = useState<string | null>(null);

  if (!isOpen) return null;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

    try {
      if (mode === 'login') {
        await login(email, password);
      } else {
        if (!displayName.trim()) {
          setError('Display name is required');
          return;
        }
        await register(email, password, displayName, orgName);
      }
      if (onClose) onClose();
    } catch (err: any) {
      setError(err.message || 'Authentication failed');
    }
  };

  const handleDemoFill = () => {
    setEmail('admin@atlas.enterprise');
    setPassword('AtlasSecure2026!');
    setDisplayName('Executive Admin');
    setOrgName('ATLAS Global Corp');
  };

  return (
    <div className="auth-overlay">
      <div className="auth-modal-card">
        {/* Header */}
        <div className="auth-header">
          <div className="auth-logo-badge">
            <Shield size={28} className="auth-shield-icon" />
          </div>
          <h2>ATLAS Multi-Tenant OS</h2>
          <p className="auth-subtitle">
            {mode === 'login'
              ? 'Enter your credentials to access your organization workspace'
              : 'Provision a new tenant organization with enterprise security'}
          </p>
        </div>

        {/* Mode Switcher Tabs */}
        <div className="auth-tabs">
          <button
            type="button"
            className={`auth-tab-btn ${mode === 'login' ? 'active' : ''}`}
            onClick={() => { setMode('login'); setError(null); }}
          >
            Sign In
          </button>
          <button
            type="button"
            className={`auth-tab-btn ${mode === 'register' ? 'active' : ''}`}
            onClick={() => { setMode('register'); setError(null); }}
          >
            Register Workspace
          </button>
        </div>

        {error && (
          <div className="auth-error-banner">
            <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="auth-form">
          {mode === 'register' && (
            <>
              <div className="auth-field">
                <label>Display Name</label>
                <div className="auth-input-wrapper">
                  <User size={16} className="auth-field-icon" />
                  <input
                    type="text"
                    required
                    placeholder="e.g. Alexandra Vance"
                    value={displayName}
                    onChange={(e) => setDisplayName(e.target.value)}
                  />
                </div>
              </div>

              <div className="auth-field">
                <label>Organization Name</label>
                <div className="auth-input-wrapper">
                  <Building size={16} className="auth-field-icon" />
                  <input
                    type="text"
                    placeholder="e.g. Acme Corporation"
                    value={orgName}
                    onChange={(e) => setOrgName(e.target.value)}
                  />
                </div>
              </div>
            </>
          )}

          <div className="auth-field">
            <label>Work Email</label>
            <div className="auth-input-wrapper">
              <Mail size={16} className="auth-field-icon" />
              <input
                type="email"
                required
                placeholder="name@company.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
              />
            </div>
          </div>

          <div className="auth-field">
            <label>Password</label>
            <div className="auth-input-wrapper">
              <Key size={16} className="auth-field-icon" />
              <input
                type="password"
                required
                placeholder="••••••••••••"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
              />
            </div>
            {mode === 'register' && (
              <span className="auth-field-hint">Minimum 8 characters with PBKDF2-SHA256 cryptographic protection</span>
            )}
          </div>

          <div className="auth-actions">
            <button
              type="submit"
              disabled={isLoading}
              className="auth-submit-btn"
            >
              {isLoading ? (
                <span>Authenticating...</span>
              ) : (
                <>
                  <span>{mode === 'login' ? 'Sign In to Workspace' : 'Create Organization & Join'}</span>
                  <ArrowRight size={16} />
                </>
              )}
            </button>
          </div>
        </form>

        <div className="auth-demo-shortcut">
          <button
            type="button"
            className="auth-demo-btn"
            onClick={handleDemoFill}
          >
            <Sparkles size={14} />
            <span>Fill Demo Credentials</span>
          </button>
        </div>
      </div>
    </div>
  );
};
