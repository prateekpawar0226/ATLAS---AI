import React, { useState } from 'react';
import { useAuth } from '../auth/AuthContext';
import { Shield, Key, Mail, User, Building, ArrowRight, Eye, EyeOff, Sparkles, X, CheckCircle, AlertCircle } from 'lucide-react';

interface AuthModalProps {
  isOpen: boolean;
  onClose?: () => void;
}

export const AuthModal: React.FC<AuthModalProps> = ({ isOpen, onClose }) => {
  const { login, loginAsGuest, register, isLoading } = useAuth();
  const [mode, setMode] = useState<'login' | 'register'>('login');
  const [step, setStep] = useState<'credentials' | '2fa'>('credentials');

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [twoFactorCode, setTwoFactorCode] = useState('');
  const [twoFactorToken, setTwoFactorToken] = useState<string | null>(null);
  const [displayName, setDisplayName] = useState('');
  const [orgName, setOrgName] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [isGuestLoading, setIsGuestLoading] = useState(false);

  if (!isOpen) return null;

  const handleGuestLogin = async () => {
    setError(null);
    setIsGuestLoading(true);
    try {
      await loginAsGuest();
      if (onClose) onClose();
    } catch (err: any) {
      setError(err.message || 'Failed to start guest session. Please try again.');
    } finally {
      setIsGuestLoading(false);
    }
  };

  const handleQuickFillOwner = () => {
    setEmail('Prateek@atlas.com');
    setPassword('Prateek@atlas0226');
    setError(null);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

    try {
      if (mode === 'login') {
        if (step === '2fa') {
          // Submit 2FA Code
          const cleanCode = twoFactorCode.trim();
          if (!cleanCode) {
            setError('Please enter your 6-digit verification PIN (022626).');
            return;
          }
          const tokens = await login(email, password, cleanCode, twoFactorToken || undefined);
          if (!tokens.requires_2fa && onClose) {
            onClose();
          }
        } else {
          // Submit email and password
          const tokens = await login(email, password);
          if (tokens.requires_2fa) {
            setStep('2fa');
            setTwoFactorToken(tokens.two_factor_token || null);
            setTwoFactorCode('022626'); // Pre-populate the strict owner PIN for smooth experience
            return;
          }
          if (onClose) onClose();
        }
      } else {
        if (!displayName.trim()) {
          setError('Display name is required');
          return;
        }
        if (!email.trim()) {
          setError('Work email is required');
          return;
        }
        if (!password) {
          setError('Password is required');
          return;
        }
        await register(email, password, displayName, orgName || `${displayName.trim()}'s Workspace`);
        if (onClose) onClose();
      }
    } catch (err: any) {
      setError(err.message || 'Authentication failed. Please check your credentials.');
    }
  };

  const handleBackToLogin = () => {
    setStep('credentials');
    setTwoFactorCode('');
    setTwoFactorToken(null);
    setError(null);
  };

  return (
    <div className="auth-overlay" style={{ backdropFilter: 'blur(6px)', zIndex: 9999 }}>
      <div className="auth-modal-card" style={{ maxWidth: '460px', width: '92%', position: 'relative' }}>
        {/* Close Button */}
        {onClose && (
          <button
            onClick={onClose}
            aria-label="Close modal"
            style={{
              position: 'absolute',
              top: '1rem',
              right: '1rem',
              background: '#f1f3f4',
              border: 'none',
              borderRadius: '50%',
              width: '32px',
              height: '32px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              cursor: 'pointer',
              color: '#5f6368',
              transition: 'background 0.2s ease',
            }}
          >
            <X size={16} />
          </button>
        )}

        {/* Header */}
        <div className="auth-header" style={{ textAlign: 'center', paddingBottom: '0.75rem' }}>
          <div className="auth-logo-badge" style={{ margin: '0 auto 0.75rem auto' }}>
            <Shield size={28} className="auth-shield-icon" />
          </div>
          <h2>{step === '2fa' ? '2-Step Verification' : 'ATLAS Enterprise OS'}</h2>
          <p className="auth-subtitle">
            {step === '2fa'
              ? `Enter your 6-digit owner PIN for ${email}`
              : mode === 'login'
              ? 'Sign in with your enterprise credentials'
              : 'Provision a new workspace organization with enterprise guardrails'}
          </p>
        </div>

        {/* Mode Switcher Tabs (Hidden during 2FA step) */}
        {step === 'credentials' && (
          <div className="auth-tabs" style={{ marginBottom: '1.25rem' }}>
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
        )}

        {/* Instant Guest Access Button */}
        {step === 'credentials' && (
          <div style={{ marginBottom: '1rem' }}>
            <button
              type="button"
              onClick={handleGuestLogin}
              disabled={isLoading || isGuestLoading}
              style={{
                width: '100%',
                padding: '0.75rem 1rem',
                borderRadius: '10px',
                background: 'linear-gradient(135deg, #e8f0fe 0%, #d2e3fc 100%)',
                border: '1.5px solid #1a73e8',
                color: '#1a73e8',
                fontSize: '0.88rem',
                fontWeight: 700,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                gap: '0.5rem',
                cursor: 'pointer',
                boxShadow: '0 2px 6px rgba(26, 115, 232, 0.12)',
                transition: 'all 0.2s ease',
              }}
            >
              <Sparkles size={16} color="#1a73e8" />
              <span>{isGuestLoading ? 'Entering Workspace...' : '🚀 Instant Guest Login (1-Click Access)'}</span>
            </button>
          </div>
        )}

        {/* Quick Fill Helper for Owner (Login Mode) */}
        {step === 'credentials' && mode === 'login' && (
          <div style={{ display: 'flex', justifyContent: 'center', marginBottom: '0.85rem' }}>
            <button
              type="button"
              onClick={handleQuickFillOwner}
              style={{
                background: 'none',
                border: 'none',
                color: '#1a73e8',
                fontSize: '0.76rem',
                fontWeight: 600,
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '0.3rem',
                padding: '0.2rem 0.5rem',
                borderRadius: '6px',
              }}
            >
              <CheckCircle size={13} color="#1a73e8" />
              <span>Auto-Fill Owner Credentials (Prateek@atlas.com)</span>
            </button>
          </div>
        )}

        {error && (
          <div className="auth-error-banner" style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '1rem', background: '#fce8e6', border: '1px solid #fad2cf', color: '#c5221f', borderRadius: '8px', padding: '0.65rem 0.85rem', fontSize: '0.82rem' }}>
            <AlertCircle size={16} color="#c5221f" />
            <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="auth-form">
          {step === '2fa' ? (
            /* 2-Step Verification PIN Screen */
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', marginTop: '0.25rem' }}>
              <div
                style={{
                  background: '#e8f0fe',
                  borderRadius: '12px',
                  padding: '0.85rem 1rem',
                  border: '1px solid #d2e3fc',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.75rem',
                }}
              >
                <Key size={20} color="#1a73e8" />
                <div style={{ fontSize: '0.82rem', color: '#1f1f1f' }}>
                  <strong>Owner Security Verification:</strong> Enter your 6-digit PIN <strong>022626</strong> to complete sign-in.
                </div>
              </div>

              <div className="auth-field">
                <label style={{ fontSize: '0.85rem', fontWeight: 600, color: '#444746' }}>
                  6-Digit Verification PIN
                </label>
                <div className="auth-input-wrapper">
                  <Key size={18} className="auth-field-icon" />
                  <input
                    type="text"
                    required
                    maxLength={6}
                    autoFocus
                    placeholder="022626"
                    value={twoFactorCode}
                    onChange={(e) => setTwoFactorCode(e.target.value.replace(/\s+/g, ''))}
                    style={{
                      letterSpacing: '0.35rem',
                      textAlign: 'center',
                      fontSize: '1.35rem',
                      fontWeight: 700,
                      fontFamily: 'monospace',
                    }}
                  />
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: '0.35rem' }}>
                  <span className="auth-field-hint" style={{ fontSize: '0.76rem', color: '#5f6368' }}>
                    Owner Verification PIN: <strong>022626</strong>
                  </span>
                  <button
                    type="button"
                    onClick={() => setTwoFactorCode('022626')}
                    style={{ background: 'none', border: 'none', color: '#1a73e8', fontSize: '0.76rem', fontWeight: 600, cursor: 'pointer' }}
                  >
                    Insert 022626
                  </button>
                </div>
              </div>

              <div className="auth-actions" style={{ marginTop: '0.75rem' }}>
                <button
                  type="submit"
                  disabled={isLoading}
                  className="auth-submit-btn"
                  style={{ width: '100%', padding: '0.85rem' }}
                >
                  {isLoading ? (
                    <span>Verifying Code...</span>
                  ) : (
                    <>
                      <span>Verify & Unlock Workspace</span>
                      <ArrowRight size={16} />
                    </>
                  )}
                </button>
              </div>

              <div style={{ textAlign: 'center', marginTop: '0.5rem' }}>
                <button
                  type="button"
                  onClick={handleBackToLogin}
                  style={{
                    background: 'none',
                    border: 'none',
                    color: '#1a73e8',
                    fontSize: '0.82rem',
                    cursor: 'pointer',
                    fontWeight: 600,
                  }}
                >
                  ← Back to Email & Password
                </button>
              </div>
            </div>
          ) : (
            /* Standard Email & Password Screen */
            <>
              {mode === 'register' && (
                <>
                  <div className="auth-field">
                    <label>Display Name *</label>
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
                    <label>Organization Name (Optional)</label>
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
                <label>Work Email *</label>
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
                  <label>Password *</label>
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
                    placeholder="Enter password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                  />
                </div>
                {mode === 'register' && (
                  <span className="auth-field-hint" style={{ fontSize: '0.74rem', color: '#5f6368', marginTop: '0.25rem' }}>
                    Encrypted with PBKDF2-SHA256 zero-knowledge hashing
                  </span>
                )}
              </div>

              <div className="auth-actions" style={{ marginTop: '1rem' }}>
                <button
                  type="submit"
                  disabled={isLoading || isGuestLoading}
                  className="auth-submit-btn"
                  style={{ width: '100%', padding: '0.85rem' }}
                >
                  {isLoading ? (
                    <span>{mode === 'login' ? 'Authenticating...' : 'Creating Workspace...'}</span>
                  ) : (
                    <>
                      <span>{mode === 'login' ? 'Sign In to Workspace' : 'Create Organization & Join'}</span>
                      <ArrowRight size={16} />
                    </>
                  )}
                </button>
              </div>
            </>
          )}
        </form>
      </div>
    </div>
  );
};
