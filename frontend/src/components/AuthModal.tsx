import React, { useState } from 'react';
import { useAuth } from '../auth/AuthContext';
import { Shield, Key, Mail, User, Building, ArrowRight, Zap, Eye, EyeOff } from 'lucide-react';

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
  const [showPassword, setShowPassword] = useState(false);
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
      setError(err.message || 'Authentication failed. Please check your credentials.');
    }
  };

  const handleQuickOwnerLogin = async () => {
    setError(null);
    try {
      await login('Prateek@atlas(owner).com', 'Prateek@atlas0226');
      if (onClose) onClose();
    } catch (err: any) {
      try {
        await register('Prateek@atlas(owner).com', 'Prateek@atlas0226', 'Prateek (Owner)', 'Acme Global Dynamics');
        if (onClose) onClose();
      } catch (regErr: any) {
        try {
          await login('prateek@atlas.com', 'Prateek@atlas0226');
          if (onClose) onClose();
        } catch {
          setError(err.message || regErr.message || 'Owner authentication failed. Please try again.');
        }
      }
    }
  };

  return (
    <div className="auth-overlay">
      <div className="auth-modal-card">
        {/* Header */}
        <div className="auth-header">
          <div className="auth-logo-badge">
            <Shield size={28} className="auth-shield-icon" />
          </div>
          <h2>ATLAS Enterprise OS</h2>
          <p className="auth-subtitle">
            {mode === 'login'
              ? 'Sign in with your enterprise credentials'
              : 'Provision a new multi-tenant organization with enterprise guardrails'}
          </p>
        </div>

        {/* 1-Click Fast Track Owner Login Button */}
        <div style={{ marginBottom: '1.25rem' }}>
          <button
            type="button"
            onClick={handleQuickOwnerLogin}
            disabled={isLoading}
            style={{
              width: '100%',
              padding: '0.85rem 1rem',
              borderRadius: '12px',
              border: '2px solid #1a73e8',
              background: 'linear-gradient(135deg, #1a73e8 0%, #1557b0 100%)',
              color: '#ffffff',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: '0.6rem',
              fontSize: '0.92rem',
              fontWeight: 700,
              cursor: 'pointer',
              boxShadow: '0 4px 14px rgba(26, 115, 232, 0.35)',
              transition: 'all 0.2s ease',
            }}
          >
            <Zap size={18} fill="#ffffff" />
            <span>⚡ 1-Click Login as Workspace Owner (Prateek)</span>
          </button>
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
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <label>Password</label>
              <button
                type="button"
                onClick={() => setShowPassword(!showPassword)}
                style={{
                  background: 'none',
                  border: 'none',
                  color: '#1a73e8',
                  fontSize: '0.75rem',
                  cursor: 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.2rem',
                  padding: 0,
                  marginBottom: '0.25rem',
                }}
              >
                {showPassword ? <EyeOff size={13} /> : <Eye size={13} />}
                <span>{showPassword ? 'Hide' : 'Show'}</span>
              </button>
            </div>
            <div className="auth-input-wrapper">
              <Key size={16} className="auth-field-icon" />
              <input
                type={showPassword ? 'text' : 'password'}
                required
                placeholder="••••••••••••"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
              />
            </div>
            {mode === 'register' && (
              <span className="auth-field-hint">Encrypted with PBKDF2-SHA256 zero-knowledge hashing</span>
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
      </div>
    </div>
  );
};
