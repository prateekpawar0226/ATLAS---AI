import React, { useState, useEffect } from 'react';
import {
  Cpu,
  Key,
  Shield,
  CheckCircle2,
  AlertCircle,
  ExternalLink,
  Sparkles,
  RefreshCw,
  Plus,
  Trash2,
  Lock,
  Zap,
  ArrowRight,
  Eye,
  EyeOff,
} from 'lucide-react';
import { useAuth } from '../auth/AuthContext';
import {
  listGatewayKeys,
  addGatewayKey,
  deleteGatewayKey,
  testGatewayKey,
  GatewayKeyItem,
} from '../services/api';

interface GatewaySettingsModalProps {
  isOpen: boolean;
  onClose: () => void;
}

export const GatewaySettingsModal: React.FC<GatewaySettingsModalProps> = ({
  isOpen,
  onClose,
}) => {
  const { user, currentOrg } = useAuth();
  const isOwner = currentOrg?.role === 'OWNER' || (user?.organizations && user.organizations.some(o => o.role === 'OWNER'));

  const [keys, setKeys] = useState<GatewayKeyItem[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);

  // Add Key Form State
  const [showAddForm, setShowAddForm] = useState(false);
  const [newProvider, setNewProvider] = useState('gemini');
  const [newRawKey, setNewRawKey] = useState('');
  const [newLabel, setNewLabel] = useState('Secondary Gemini Key');
  const [newPriority, setNewPriority] = useState(2);
  const [showKeyText, setShowKeyText] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);

  // Key Test state
  const [testingKeyId, setTestingKeyId] = useState<string | null>(null);

  const fetchKeys = async () => {
    if (!isOwner) return;
    setIsLoading(true);
    setErrorMessage(null);
    try {
      const data = await listGatewayKeys();
      setKeys(data);
    } catch (err: any) {
      setErrorMessage(err.message || 'Failed to load key pool.');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    if (isOpen && isOwner) {
      fetchKeys();
    }
  }, [isOpen, isOwner]);

  const handleAddKey = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newRawKey.trim()) {
      setErrorMessage('Please enter a valid API key.');
      return;
    }
    setIsSubmitting(true);
    setErrorMessage(null);
    setSuccessMessage(null);
    try {
      await addGatewayKey({
        provider: newProvider,
        api_key: newRawKey.trim(),
        label: newLabel || `${newProvider.toUpperCase()} Key`,
        priority: newPriority,
      });
      setSuccessMessage('New API key added to the multi-key failover pool!');
      setNewRawKey('');
      setShowAddForm(false);
      await fetchKeys();
    } catch (err: any) {
      setErrorMessage(err.message || 'Failed to add key to pool.');
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleDeleteKey = async (keyId: string) => {
    if (!window.confirm('Remove this API key from the failover pool?')) return;
    try {
      await deleteGatewayKey(keyId);
      setSuccessMessage('Key removed from pool.');
      await fetchKeys();
    } catch (err: any) {
      setErrorMessage(err.message || 'Failed to delete key.');
    }
  };

  const handleTestKey = async (keyId: string) => {
    setTestingKeyId(keyId);
    setErrorMessage(null);
    setSuccessMessage(null);
    try {
      const res = await testGatewayKey(keyId);
      setSuccessMessage(`✓ ${res.message}`);
    } catch (err: any) {
      setErrorMessage(err.message || 'Key connectivity test failed.');
    } finally {
      setTestingKeyId(null);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="modal-backdrop" style={{ zIndex: 1100 }}>
      <div
        className="modal-container google-card"
        style={{
          maxWidth: '780px',
          width: '95%',
          maxHeight: '90vh',
          display: 'flex',
          flexDirection: 'column',
          padding: 0,
          overflow: 'hidden',
          borderRadius: '16px',
        }}
      >
        {/* Modal Header */}
        <div
          style={{
            padding: '1.25rem 1.75rem',
            borderBottom: '1px solid #e0e3e7',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            background: '#ffffff',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.85rem' }}>
            <div
              style={{
                width: '40px',
                height: '40px',
                borderRadius: '10px',
                background: '#e8f0fe',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}
            >
              <Cpu size={22} color="#1a73e8" />
            </div>
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <h3 style={{ margin: 0, fontSize: '1.2rem', fontWeight: 700, color: '#202124' }}>
                  AI Gateway Multi-Key Vault
                </h3>
                <span className="google-pill google-pill-blue">
                  <Shield size={12} />
                  Owner Cryptographic Pool
                </span>
              </div>
              <p style={{ margin: 0, fontSize: '0.82rem', color: '#5f6368' }}>
                Multi-key failover pool with automatic fallback on quota exhaustion & rate limits.
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="btn-modal-close"
            style={{
              background: '#f1f3f4',
              border: 'none',
              borderRadius: '50%',
              width: '32px',
              height: '32px',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            ✕
          </button>
        </div>

        {/* Modal Body */}
        <div style={{ padding: '1.5rem 1.75rem', overflowY: 'auto', flex: 1 }}>
          {/* RBAC Guard Check */}
          {!isOwner ? (
            <div
              style={{
                padding: '2.5rem 1.5rem',
                textAlign: 'center',
                background: '#fef7e0',
                border: '1px solid #feefc3',
                borderRadius: '12px',
              }}
            >
              <Lock size={44} color="#b06000" style={{ margin: '0 auto 1rem auto' }} />
              <h4 style={{ margin: '0 0 0.5rem 0', color: '#b06000', fontSize: '1.1rem' }}>
                Access Restricted: Owner Privileges Required
              </h4>
              <p style={{ margin: 0, fontSize: '0.88rem', color: '#5f6368', maxWidth: '460px', marginInline: 'auto' }}>
                AI Gateway cryptographic keys, rotation policies, and failover pools can only be viewed and configured by the <strong>Workspace Owner</strong>.
              </p>
            </div>
          ) : (
            <>
              {/* Alert Messages */}
              {successMessage && (
                <div
                  style={{
                    padding: '0.75rem 1rem',
                    marginBottom: '1.25rem',
                    background: '#e6f4ea',
                    border: '1px solid #ceead6',
                    borderRadius: '8px',
                    color: '#137333',
                    fontSize: '0.85rem',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.5rem',
                  }}
                >
                  <CheckCircle2 size={16} />
                  <span>{successMessage}</span>
                </div>
              )}

              {errorMessage && (
                <div
                  style={{
                    padding: '0.75rem 1rem',
                    marginBottom: '1.25rem',
                    background: '#fce8e6',
                    border: '1px solid #fad2cf',
                    borderRadius: '8px',
                    color: '#c5221f',
                    fontSize: '0.85rem',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.5rem',
                  }}
                >
                  <AlertCircle size={16} />
                  <span>{errorMessage}</span>
                </div>
              )}

              {/* Automatic Failover Visual Flow */}
              <div
                style={{
                  background: '#f8fafd',
                  border: '1px solid #e0e3e7',
                  borderRadius: '12px',
                  padding: '1rem 1.25rem',
                  marginBottom: '1.5rem',
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '0.75rem' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                    <Zap size={16} color="#1a73e8" />
                    <span style={{ fontSize: '0.85rem', fontWeight: 700, color: '#202124' }}>
                      Intelligent Cascading Failover Pipeline
                    </span>
                  </div>
                  <span style={{ fontSize: '0.72rem', color: '#5f6368', fontWeight: 500 }}>
                    Zero Downtime Guarantee
                  </span>
                </div>

                <div
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.5rem',
                    fontSize: '0.76rem',
                    fontWeight: 600,
                    flexWrap: 'wrap',
                  }}
                >
                  <div style={{ background: '#ffffff', border: '1px solid #1a73e8', padding: '0.4rem 0.75rem', borderRadius: '8px', color: '#1a73e8', display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
                    <Key size={12} /> Key #1 (Primary)
                  </div>
                  <ArrowRight size={14} color="#80868b" />
                  <div style={{ background: '#ffffff', border: '1px solid #34a853', padding: '0.4rem 0.75rem', borderRadius: '8px', color: '#137333', display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
                    <Key size={12} /> Key #2 (Backup)
                  </div>
                  <ArrowRight size={14} color="#80868b" />
                  <div style={{ background: '#ffffff', border: '1px solid #fbbc04', padding: '0.4rem 0.75rem', borderRadius: '8px', color: '#b06000', display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
                    <Key size={12} /> Key #3 (Standby)
                  </div>
                  <ArrowRight size={14} color="#80868b" />
                  <div style={{ background: '#e8f0fe', border: '1px solid #d2e3fc', padding: '0.4rem 0.75rem', borderRadius: '8px', color: '#1a73e8', display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
                    <Sparkles size={12} /> Offline AST Engine
                  </div>
                </div>
              </div>

              {/* Multi-Key Pool List */}
              <div style={{ marginBottom: '1.5rem' }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '0.85rem' }}>
                  <h4 style={{ margin: 0, fontSize: '0.95rem', fontWeight: 700, color: '#202124' }}>
                    Configured Keys in Pool ({keys.length})
                  </h4>
                  <div style={{ display: 'flex', gap: '0.5rem' }}>
                    <button
                      onClick={fetchKeys}
                      disabled={isLoading}
                      style={{
                        padding: '0.35rem 0.75rem',
                        fontSize: '0.75rem',
                        fontWeight: 600,
                        background: '#f1f3f4',
                        border: 'none',
                        borderRadius: '6px',
                        cursor: 'pointer',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '0.3rem',
                      }}
                    >
                      <RefreshCw size={12} className={isLoading ? 'spin' : ''} />
                      Refresh
                    </button>
                    <button
                      onClick={() => setShowAddForm(!showAddForm)}
                      style={{
                        padding: '0.35rem 0.85rem',
                        fontSize: '0.75rem',
                        fontWeight: 600,
                        background: '#1a73e8',
                        color: '#ffffff',
                        border: 'none',
                        borderRadius: '6px',
                        cursor: 'pointer',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '0.3rem',
                      }}
                    >
                      <Plus size={14} />
                      Add Key
                    </button>
                  </div>
                </div>

                {isLoading && keys.length === 0 ? (
                  <div style={{ textAlign: 'center', padding: '2rem', color: '#5f6368', fontSize: '0.85rem' }}>
                    Loading cryptographic keys...
                  </div>
                ) : keys.length === 0 ? (
                  <div
                    style={{
                      padding: '1.5rem',
                      textAlign: 'center',
                      background: '#f8fafd',
                      borderRadius: '10px',
                      border: '1px dashed #dadce0',
                      color: '#5f6368',
                      fontSize: '0.85rem',
                    }}
                  >
                    No additional keys configured. Operating on the primary system key.
                  </div>
                ) : (
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                    {keys.map((k, idx) => (
                      <div
                        key={k.key_id}
                        style={{
                          background: '#ffffff',
                          border: '1px solid #e0e3e7',
                          borderRadius: '10px',
                          padding: '0.85rem 1.15rem',
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'space-between',
                          boxShadow: '0 1px 2px rgba(60,64,67,0.05)',
                        }}
                      >
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.85rem' }}>
                          <div
                            style={{
                              width: '34px',
                              height: '34px',
                              borderRadius: '8px',
                              background: idx === 0 ? '#e8f0fe' : '#f1f3f4',
                              display: 'flex',
                              alignItems: 'center',
                              justifyContent: 'center',
                            }}
                          >
                            <Key size={16} color={idx === 0 ? '#1a73e8' : '#5f6368'} />
                          </div>
                          <div>
                            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                              <span style={{ fontSize: '0.88rem', fontWeight: 700, color: '#202124' }}>
                                {k.label}
                              </span>
                              <span
                                style={{
                                  fontSize: '0.68rem',
                                  fontWeight: 700,
                                  padding: '0.1rem 0.45rem',
                                  borderRadius: '4px',
                                  background: idx === 0 ? '#e8f0fe' : '#f1f3f4',
                                  color: idx === 0 ? '#1a73e8' : '#5f6368',
                                }}
                              >
                                Priority #{k.priority}
                              </span>
                              <span
                                className={`google-pill ${
                                  k.status === 'ACTIVE'
                                    ? 'google-pill-green'
                                    : k.status === 'COOLDOWN'
                                    ? 'google-pill-yellow'
                                    : 'google-pill-red'
                                }`}
                              >
                                {k.status}
                              </span>
                            </div>
                            <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginTop: '0.2rem' }}>
                              <code style={{ fontSize: '0.78rem', color: '#1a73e8', background: '#f8fafd', padding: '0.1rem 0.35rem', borderRadius: '4px' }}>
                                {k.masked_key}
                              </code>
                              <span style={{ fontSize: '0.72rem', color: '#80868b' }}>
                                Provider: <strong>{k.provider.toUpperCase()}</strong>
                              </span>
                              <span style={{ fontSize: '0.72rem', color: '#80868b' }}>
                                Requests: {k.total_requests}
                              </span>
                            </div>
                          </div>
                        </div>

                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                          <button
                            onClick={() => handleTestKey(k.key_id)}
                            disabled={testingKeyId === k.key_id}
                            style={{
                              padding: '0.35rem 0.75rem',
                              fontSize: '0.75rem',
                              fontWeight: 600,
                              background: '#e6f4ea',
                              color: '#137333',
                              border: '1px solid #ceead6',
                              borderRadius: '6px',
                              cursor: 'pointer',
                            }}
                          >
                            {testingKeyId === k.key_id ? 'Testing...' : 'Test'}
                          </button>
                          <button
                            onClick={() => handleDeleteKey(k.key_id)}
                            style={{
                              padding: '0.35rem 0.6rem',
                              fontSize: '0.75rem',
                              background: '#fce8e6',
                              color: '#c5221f',
                              border: '1px solid #fad2cf',
                              borderRadius: '6px',
                              cursor: 'pointer',
                            }}
                            title="Remove Key"
                          >
                            <Trash2 size={13} />
                          </button>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              {/* Add Key Form Drawer */}
              {showAddForm && (
                <form
                  onSubmit={handleAddKey}
                  style={{
                    background: '#f8fafd',
                    border: '1px solid #d2e3fc',
                    borderRadius: '12px',
                    padding: '1.25rem',
                    marginBottom: '1.5rem',
                  }}
                >
                  <h4 style={{ margin: '0 0 1rem 0', fontSize: '0.95rem', fontWeight: 700, color: '#1a73e8', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                    <Plus size={16} /> Add Fallback Key to Pool
                  </h4>

                  <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem', marginBottom: '1rem' }}>
                    <div>
                      <label style={{ display: 'block', fontSize: '0.78rem', fontWeight: 600, color: '#202124', marginBottom: '0.35rem' }}>
                        Provider
                      </label>
                      <select
                        value={newProvider}
                        onChange={(e) => setNewProvider(e.target.value)}
                        style={{
                          width: '100%',
                          padding: '0.55rem 0.75rem',
                          borderRadius: '8px',
                          border: '1px solid #dadce0',
                          fontSize: '0.85rem',
                          background: '#ffffff',
                        }}
                      >
                        <option value="gemini">Google Gemini (Recommended / Free Tier)</option>
                        <option value="openai">OpenAI (GPT-4o / GPT-4o-mini)</option>
                        <option value="anthropic">Anthropic (Claude 3.5 Sonnet)</option>
                        <option value="openrouter">OpenRouter (Multi-Model Hub)</option>
                        <option value="custom">Custom OpenAI-Compatible API</option>
                      </select>
                    </div>

                    <div>
                      <label style={{ display: 'block', fontSize: '0.78rem', fontWeight: 600, color: '#202124', marginBottom: '0.35rem' }}>
                        Priority Rank (1 = Primary, 2 = Secondary, 3 = Backup)
                      </label>
                      <select
                        value={newPriority}
                        onChange={(e) => setNewPriority(Number(e.target.value))}
                        style={{
                          width: '100%',
                          padding: '0.55rem 0.75rem',
                          borderRadius: '8px',
                          border: '1px solid #dadce0',
                          fontSize: '0.85rem',
                          background: '#ffffff',
                        }}
                      >
                        <option value={1}>1 — Primary Failover Rank</option>
                        <option value={2}>2 — Secondary Failover Rank</option>
                        <option value={3}>3 — Tertiary Backup Rank</option>
                        <option value={4}>4 — Standby Quota Rank</option>
                      </select>
                    </div>
                  </div>

                  <div style={{ marginBottom: '1rem' }}>
                    <label style={{ display: 'block', fontSize: '0.78rem', fontWeight: 600, color: '#202124', marginBottom: '0.35rem' }}>
                      Key Label / Purpose
                    </label>
                    <input
                      type="text"
                      value={newLabel}
                      onChange={(e) => setNewLabel(e.target.value)}
                      placeholder="e.g. Gemini 2.0 Flash Backup Key"
                      style={{
                        width: '100%',
                        padding: '0.55rem 0.75rem',
                        borderRadius: '8px',
                        border: '1px solid #dadce0',
                        fontSize: '0.85rem',
                        background: '#ffffff',
                      }}
                    />
                  </div>

                  <div style={{ marginBottom: '1.25rem' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.35rem' }}>
                      <label style={{ fontSize: '0.78rem', fontWeight: 600, color: '#202124' }}>
                        API Key Secret
                      </label>
                      <button
                        type="button"
                        onClick={() => setShowKeyText(!showKeyText)}
                        style={{
                          background: 'none',
                          border: 'none',
                          color: '#1a73e8',
                          fontSize: '0.75rem',
                          cursor: 'pointer',
                          display: 'flex',
                          alignItems: 'center',
                          gap: '0.25rem',
                        }}
                      >
                        {showKeyText ? <EyeOff size={12} /> : <Eye size={12} />}
                        {showKeyText ? 'Hide' : 'Reveal'}
                      </button>
                    </div>
                    <input
                      type={showKeyText ? 'text' : 'password'}
                      value={newRawKey}
                      onChange={(e) => setNewRawKey(e.target.value)}
                      placeholder="Paste your API key here (e.g. AQ.Ab8... or sk-...)"
                      style={{
                        width: '100%',
                        padding: '0.55rem 0.75rem',
                        borderRadius: '8px',
                        border: '1px solid #dadce0',
                        fontSize: '0.85rem',
                        background: '#ffffff',
                        fontFamily: 'monospace',
                      }}
                    />
                  </div>

                  <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '0.65rem' }}>
                    <button
                      type="button"
                      onClick={() => setShowAddForm(false)}
                      style={{
                        padding: '0.5rem 1rem',
                        borderRadius: '8px',
                        border: '1px solid #dadce0',
                        background: '#ffffff',
                        fontSize: '0.82rem',
                        fontWeight: 600,
                        cursor: 'pointer',
                      }}
                    >
                      Cancel
                    </button>
                    <button
                      type="submit"
                      disabled={isSubmitting}
                      className="google-btn-primary"
                      style={{
                        padding: '0.5rem 1.25rem',
                        fontSize: '0.82rem',
                      }}
                    >
                      {isSubmitting ? 'Adding...' : 'Save to Pool'}
                    </button>
                  </div>
                </form>
              )}

              {/* Free Google Gemini Provider Helper */}
              <div
                style={{
                  background: '#f8fafd',
                  border: '1px solid #e0e3e7',
                  borderRadius: '12px',
                  padding: '1.15rem',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                }}
              >
                <div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', marginBottom: '0.2rem' }}>
                    <Sparkles size={16} color="#1a73e8" />
                    <span style={{ fontSize: '0.88rem', fontWeight: 700, color: '#202124' }}>
                      Get Free Google Gemini API Keys
                    </span>
                  </div>
                  <span style={{ fontSize: '0.78rem', color: '#5f6368' }}>
                    Google AI Studio provides a free tier for Gemini 1.5 & 2.0 Flash models with high RPM rate limits.
                  </span>
                </div>
                <a
                  href="https://aistudio.google.com/app/apikey"
                  target="_blank"
                  rel="noopener noreferrer"
                  style={{
                    padding: '0.45rem 0.9rem',
                    fontSize: '0.78rem',
                    fontWeight: 600,
                    background: '#ffffff',
                    border: '1px solid #dadce0',
                    borderRadius: '8px',
                    color: '#1a73e8',
                    textDecoration: 'none',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.35rem',
                    boxShadow: '0 1px 2px rgba(60,64,67,0.08)',
                  }}
                >
                  <span>Google AI Studio</span>
                  <ExternalLink size={13} />
                </a>
              </div>
            </>
          )}
        </div>

        {/* Modal Footer */}
        <div
          style={{
            padding: '1rem 1.75rem',
            borderTop: '1px solid #e0e3e7',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'flex-end',
            background: '#ffffff',
          }}
        >
          <button
            onClick={onClose}
            className="google-btn-primary"
            style={{
              padding: '0.55rem 1.5rem',
              fontSize: '0.85rem',
            }}
          >
            Done
          </button>
        </div>
      </div>
    </div>
  );
};
