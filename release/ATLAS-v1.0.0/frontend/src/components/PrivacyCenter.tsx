import React, { useState, useEffect } from 'react';
import {
  PrivacySettingsItem,
  DataExportRecordItem,
  DataDeletionRequestItem,
} from '../types';
import {
  getPrivacySettings,
  updatePrivacySettings,
  requestPortabilityExport,
  listPortabilityExports,
  requestDataDeletion,
  listDataDeletions,
} from '../services/api';

type TabType = 'retention' | 'export' | 'erasure' | 'ai-governance';

export const PrivacyCenter: React.FC = () => {
  const [activeTab, setActiveTab] = useState<TabType>('retention');
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);

  const [settings, setSettings] = useState<PrivacySettingsItem | null>(null);
  const [exportsList, setExportsList] = useState<DataExportRecordItem[]>([]);
  const [deletionsList, setDeletionsList] = useState<DataDeletionRequestItem[]>([]);

  // Retention Form State
  const [convRetention, setConvRetention] = useState<number>(365);
  const [memRetention, setMemRetention] = useState<number>(730);
  const [auditRetention, setAuditRetention] = useState<number>(1095);
  const [analyticsOptIn, setAnalyticsOptIn] = useState<boolean>(true);
  const [isSavingSettings, setIsSavingSettings] = useState<boolean>(false);

  // Export State
  const [isExporting, setIsExporting] = useState<boolean>(false);
  const [lastExportPayload, setLastExportPayload] = useState<any | null>(null);

  // Deletion Form State
  const [deletionScope, setDeletionScope] = useState<string>('ORGANIZATION');
  const [gracePeriod, setGracePeriod] = useState<number>(14);
  const [isSchedulingDeletion, setIsSchedulingDeletion] = useState<boolean>(false);

  useEffect(() => {
    fetchPrivacyData();
  }, [activeTab]);

  const fetchPrivacyData = async () => {
    setLoading(true);
    setError(null);
    try {
      if (activeTab === 'retention') {
        const s = await getPrivacySettings();
        setSettings(s);
        setConvRetention(s.conversation_retention_days || 365);
        setMemRetention(s.memory_retention_days || 730);
        setAuditRetention(s.audit_retention_days || 1095);
        setAnalyticsOptIn(s.analytics_participation ?? true);
      } else if (activeTab === 'export') {
        const exp = await listPortabilityExports();
        setExportsList(exp);
      } else if (activeTab === 'erasure') {
        const del = await listDataDeletions();
        setDeletionsList(del);
      }
    } catch (err: any) {
      setError(err.message || 'Failed to load privacy data');
    } finally {
      setLoading(false);
    }
  };

  const handleSaveSettings = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSavingSettings(true);
    setError(null);
    setSuccessMsg(null);
    try {
      const updated = await updatePrivacySettings({
        conversation_retention_days: convRetention,
        memory_retention_days: memRetention,
        audit_retention_days: auditRetention,
        analytics_participation: analyticsOptIn,
      });
      setSettings(updated);
      setSuccessMsg('Privacy & retention policies successfully saved.');
    } catch (err: any) {
      setError(err.message || 'Failed to save settings');
    } finally {
      setIsSavingSettings(false);
    }
  };

  const handleTriggerExport = async () => {
    setIsExporting(true);
    setError(null);
    setSuccessMsg(null);
    try {
      const res = await requestPortabilityExport();
      setLastExportPayload(res.payload);
      setSuccessMsg(`Export generated: ${res.filename} (${(res.size_bytes / 1024).toFixed(1)} KB, SHA-256: ${res.sha256.substring(0, 12)}...)`);
      const updatedList = await listPortabilityExports();
      setExportsList(updatedList);
    } catch (err: any) {
      setError(err.message || 'Export generation failed');
    } finally {
      setIsExporting(false);
    }
  };

  const handleScheduleDeletion = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSchedulingDeletion(true);
    setError(null);
    setSuccessMsg(null);
    try {
      const res = await requestDataDeletion({
        scope: deletionScope,
        grace_period_days: gracePeriod,
      });
      setSuccessMsg(`Erasure request scheduled for ${new Date(res.scheduled_for).toLocaleDateString()}. Core audit logs are preserved.`);
      const updated = await listDataDeletions();
      setDeletionsList(updated);
    } catch (err: any) {
      setError(err.message || 'Failed to schedule erasure request');
    } finally {
      setIsSchedulingDeletion(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header Banner */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 relative overflow-hidden">
        <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
          <div>
            <div className="flex items-center gap-2 mb-2">
              <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-500/20 text-emerald-400 border border-emerald-500/30">
                Phase 14 Privacy & Governance
              </span>
              <span className="text-xs text-slate-400">Technical Controls Implemented</span>
            </div>
            <h1 className="text-2xl font-bold text-slate-100">Customer Privacy & Data Governance Center</h1>
            <p className="text-sm text-slate-400 mt-1 max-w-2xl">
              Configure data retention windows, trigger credential-free data portability exports, and manage right-to-erasure workflows.
            </p>
          </div>
        </div>

        {/* Technical Notice Alert */}
        <div className="mt-4 p-3 bg-slate-950/60 border border-slate-800 rounded-lg text-xs text-slate-400 flex items-center gap-2">
          <span className="text-amber-400 font-bold">ℹ NOTICE:</span>
          <span>Technical privacy controls and data minimization policies only. Does NOT constitute formal legal or regulatory certification.</span>
        </div>
      </div>

      {/* Tabs */}
      <div className="flex border-b border-slate-800 space-x-2">
        <button
          onClick={() => setActiveTab('retention')}
          className={`px-4 py-2.5 text-sm font-medium transition-colors border-b-2 ${
            activeTab === 'retention'
              ? 'border-emerald-500 text-emerald-400'
              : 'border-transparent text-slate-400 hover:text-slate-200'
          }`}
        >
          Data Retention Policies
        </button>
        <button
          onClick={() => setActiveTab('export')}
          className={`px-4 py-2.5 text-sm font-medium transition-colors border-b-2 ${
            activeTab === 'export'
              ? 'border-emerald-500 text-emerald-400'
              : 'border-transparent text-slate-400 hover:text-slate-200'
          }`}
        >
          Data Portability Export
        </button>
        <button
          onClick={() => setActiveTab('erasure')}
          className={`px-4 py-2.5 text-sm font-medium transition-colors border-b-2 ${
            activeTab === 'erasure'
              ? 'border-emerald-500 text-emerald-400'
              : 'border-transparent text-slate-400 hover:text-slate-200'
          }`}
        >
          Right-to-Erasure Workflow
        </button>
        <button
          onClick={() => setActiveTab('ai-governance')}
          className={`px-4 py-2.5 text-sm font-medium transition-colors border-b-2 ${
            activeTab === 'ai-governance'
              ? 'border-emerald-500 text-emerald-400'
              : 'border-transparent text-slate-400 hover:text-slate-200'
          }`}
        >
          AI Data Governance
        </button>
      </div>

      {/* Alerts */}
      {error && (
        <div className="p-4 bg-rose-500/10 border border-rose-500/30 rounded-lg text-rose-400 text-sm">
          {error}
        </div>
      )}
      {successMsg && (
        <div className="p-4 bg-emerald-500/10 border border-emerald-500/30 rounded-lg text-emerald-400 text-sm">
          {successMsg}
        </div>
      )}

      {loading ? (
        <div className="text-center py-12 text-slate-400">Loading privacy telemetry...</div>
      ) : (
        <>
          {/* TAB 1: RETENTION */}
          {activeTab === 'retention' && (
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              <div className="lg:col-span-2 bg-slate-900 border border-slate-800 rounded-xl p-6">
                <div className="flex justify-between items-center mb-4">
                  <h3 className="text-lg font-semibold text-slate-100">Lifecycle Retention Thresholds</h3>
                  {settings?.updated_at && (
                    <span className="text-xs text-slate-400">Last updated: {new Date(settings.updated_at).toLocaleDateString()}</span>
                  )}
                </div>
                <form onSubmit={handleSaveSettings} className="space-y-6">
                  <div>
                    <label className="block text-sm font-medium text-slate-300 mb-1">
                      Conversation Message Retention (Days): {convRetention}
                    </label>
                    <input
                      type="range"
                      min="30"
                      max="1825"
                      step="30"
                      value={convRetention}
                      onChange={(e) => setConvRetention(Number(e.target.value))}
                      className="w-full h-2 bg-slate-700 rounded-lg appearance-none cursor-pointer accent-emerald-500"
                    />
                    <span className="text-xs text-slate-400">Conversations older than this threshold will be pruned during scheduled maintenance.</span>
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-slate-300 mb-1">
                      AI Memory Retention (Days): {memRetention}
                    </label>
                    <input
                      type="range"
                      min="60"
                      max="3650"
                      step="60"
                      value={memRetention}
                      onChange={(e) => setMemRetention(Number(e.target.value))}
                      className="w-full h-2 bg-slate-700 rounded-lg appearance-none cursor-pointer accent-emerald-500"
                    />
                    <span className="text-xs text-slate-400">Personal & task memories older than this threshold will be soft-deleted.</span>
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-slate-300 mb-1">
                      Analytics Snapshot Retention (Days): {auditRetention}
                    </label>
                    <input
                      type="range"
                      min="90"
                      max="3650"
                      step="90"
                      value={auditRetention}
                      onChange={(e) => setAuditRetention(Number(e.target.value))}
                      className="w-full h-2 bg-slate-700 rounded-lg appearance-none cursor-pointer accent-emerald-500"
                    />
                    <span className="text-xs text-slate-400">Aggregated daily telemetry retained for trend analysis before automatic pruning.</span>
                  </div>

                  <div className="pt-4 border-t border-slate-800 flex items-center justify-between">
                    <div>
                      <span className="text-sm font-medium text-slate-200 block">Organizational Analytics Participation</span>
                      <span className="text-xs text-slate-400">Include anonymized task execution summaries in internal effectiveness scoring.</span>
                    </div>
                    <input
                      type="checkbox"
                      checked={analyticsOptIn}
                      onChange={(e) => setAnalyticsOptIn(e.target.checked)}
                      className="w-5 h-5 accent-emerald-500 rounded cursor-pointer"
                    />
                  </div>

                  <div className="flex justify-end">
                    <button
                      type="submit"
                      disabled={isSavingSettings}
                      className="px-5 py-2.5 bg-emerald-600 hover:bg-emerald-500 text-white text-sm font-medium rounded-lg transition-colors disabled:opacity-50"
                    >
                      {isSavingSettings ? 'Saving Policies...' : 'Save Retention Policies'}
                    </button>
                  </div>
                </form>
              </div>

              <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 space-y-4">
                <h4 className="text-sm font-semibold text-slate-200">Data Minimization Guarantees</h4>
                <ul className="space-y-3 text-xs text-slate-400">
                  <li className="flex items-start gap-2">
                    <span className="text-emerald-400 font-bold">✓</span>
                    <span><strong>Zero Plaintext Credential Storage:</strong> Symmetrically encrypted with Fernet AES keys at rest.</span>
                  </li>
                  <li className="flex items-start gap-2">
                    <span className="text-emerald-400 font-bold">✓</span>
                    <span><strong>Immutable Audit Logs:</strong> Security audit logs remain append-only and cannot be altered by normal user APIs.</span>
                  </li>
                  <li className="flex items-start gap-2">
                    <span className="text-emerald-400 font-bold">✓</span>
                    <span><strong>Automated Pruning:</strong> Executed deterministically via scheduled maintenance tasks.</span>
                  </li>
                </ul>
              </div>
            </div>
          )}

          {/* TAB 2: PORTABILITY EXPORT */}
          {activeTab === 'export' && (
            <div className="space-y-6">
              <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
                <div>
                  <h3 className="text-lg font-semibold text-slate-100">Customer Data Portability Archive</h3>
                  <p className="text-xs text-slate-400 mt-1">
                    Export all organization-owned metadata, AI employees, chat conversations, document indexes, and memories in structured JSON.
                  </p>
                </div>
                <button
                  onClick={handleTriggerExport}
                  disabled={isExporting}
                  className="px-5 py-2.5 bg-emerald-600 hover:bg-emerald-500 text-white text-sm font-medium rounded-lg transition-colors disabled:opacity-50 flex items-center gap-2"
                >
                  {isExporting ? 'Generating JSON Archive...' : 'Generate New Export'}
                </button>
              </div>

              {lastExportPayload && (
                <div className="bg-slate-950 border border-slate-800 rounded-xl p-4">
                  <div className="flex justify-between items-center mb-2">
                    <span className="text-xs font-semibold text-emerald-400">Generated Export Preview</span>
                    <button
                      onClick={() => {
                        const blob = new Blob([JSON.stringify(lastExportPayload, null, 2)], { type: 'application/json' });
                        const url = URL.createObjectURL(blob);
                        const a = document.createElement('a');
                        a.href = url;
                        a.download = `atlas_export_${Date.now()}.json`;
                        a.click();
                      }}
                      className="text-xs text-emerald-400 underline hover:text-emerald-300"
                    >
                      Download JSON File
                    </button>
                  </div>
                  <pre className="text-xs text-slate-300 bg-slate-900 p-4 rounded-lg overflow-x-auto max-h-64 font-mono">
                    {JSON.stringify(lastExportPayload, null, 2)}
                  </pre>
                </div>
              )}

              <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden">
                <div className="p-4 border-b border-slate-800 font-semibold text-sm text-slate-200">
                  Past Export Archives
                </div>
                <div className="overflow-x-auto">
                  <table className="w-full text-left text-sm text-slate-300">
                    <thead className="bg-slate-950/60 text-xs text-slate-400 uppercase">
                      <tr>
                        <th className="px-4 py-3">Archive File</th>
                        <th className="px-4 py-3">Status</th>
                        <th className="px-4 py-3">Size</th>
                        <th className="px-4 py-3">SHA-256 Hash</th>
                        <th className="px-4 py-3">Created</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-800">
                      {exportsList.length === 0 ? (
                        <tr>
                          <td colSpan={5} className="px-4 py-6 text-center text-slate-400 text-xs">
                            No export archives requested yet.
                          </td>
                        </tr>
                      ) : (
                        exportsList.map((exp) => (
                          <tr key={exp.id} className="hover:bg-slate-800/40">
                            <td className="px-4 py-3 font-mono text-xs text-slate-200">{exp.filename}</td>
                            <td className="px-4 py-3">
                              <span className="px-2 py-0.5 rounded text-xs bg-emerald-500/20 text-emerald-400 border border-emerald-500/30">
                                {exp.status}
                              </span>
                            </td>
                            <td className="px-4 py-3 text-xs">{(exp.size_bytes / 1024).toFixed(1)} KB</td>
                            <td className="px-4 py-3 font-mono text-xs text-slate-400">
                              {exp.sha256 ? `${exp.sha256.substring(0, 16)}...` : 'N/A'}
                            </td>
                            <td className="px-4 py-3 text-xs text-slate-400">
                              {new Date(exp.created_at).toLocaleString()}
                            </td>
                          </tr>
                        ))
                      )}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          )}

          {/* TAB 3: ERASURE */}
          {activeTab === 'erasure' && (
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              <div className="lg:col-span-1 bg-slate-900 border border-slate-800 rounded-xl p-6">
                <h3 className="text-lg font-semibold text-slate-100 mb-4">Request Data Erasure</h3>
                <form onSubmit={handleScheduleDeletion} className="space-y-4">
                  <div>
                    <label className="block text-xs font-medium text-slate-300 mb-1">Erasure Scope</label>
                    <select
                      value={deletionScope}
                      onChange={(e) => setDeletionScope(e.target.value)}
                      className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-sm text-slate-200 focus:outline-none focus:border-emerald-500"
                    >
                      <option value="ORGANIZATION">Full Organization Data</option>
                      <option value="CONVERSATIONS">All Chat Conversations & Messages</option>
                      <option value="MEMORIES">All AI Memories</option>
                    </select>
                  </div>

                  <div>
                    <label className="block text-xs font-medium text-slate-300 mb-1">Grace Period (Days)</label>
                    <input
                      type="number"
                      min="1"
                      max="90"
                      value={gracePeriod}
                      onChange={(e) => setGracePeriod(Number(e.target.value))}
                      className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-sm text-slate-200 focus:outline-none focus:border-emerald-500"
                    />
                    <span className="text-xs text-slate-400 mt-1 block">Configurable grace window before permanent data purging.</span>
                  </div>

                  <button
                    type="submit"
                    disabled={isSchedulingDeletion}
                    className="w-full mt-4 px-4 py-2.5 bg-rose-600 hover:bg-rose-500 text-white text-sm font-medium rounded-lg transition-colors disabled:opacity-50"
                  >
                    {isSchedulingDeletion ? 'Scheduling Request...' : 'Schedule Erasure Request'}
                  </button>
                </form>
              </div>

              <div className="lg:col-span-2 bg-slate-900 border border-slate-800 rounded-xl overflow-hidden">
                <div className="p-4 border-b border-slate-800 font-semibold text-sm text-slate-200">
                  Erasure Requests Log
                </div>
                <div className="overflow-x-auto">
                  <table className="w-full text-left text-sm text-slate-300">
                    <thead className="bg-slate-950/60 text-xs text-slate-400 uppercase">
                      <tr>
                        <th className="px-4 py-3">Scope</th>
                        <th className="px-4 py-3">Status</th>
                        <th className="px-4 py-3">Scheduled For</th>
                        <th className="px-4 py-3">Requested At</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-800">
                      {deletionsList.length === 0 ? (
                        <tr>
                          <td colSpan={4} className="px-4 py-6 text-center text-slate-400 text-xs">
                            No active erasure requests.
                          </td>
                        </tr>
                      ) : (
                        deletionsList.map((del) => (
                          <tr key={del.id} className="hover:bg-slate-800/40">
                            <td className="px-4 py-3 font-semibold text-xs text-slate-200">{del.scope}</td>
                            <td className="px-4 py-3">
                              <span className="px-2 py-0.5 rounded text-xs bg-amber-500/20 text-amber-400 border border-amber-500/30">
                                {del.status}
                              </span>
                            </td>
                            <td className="px-4 py-3 text-xs text-slate-300">
                              {new Date(del.scheduled_for).toLocaleDateString()}
                            </td>
                            <td className="px-4 py-3 text-xs text-slate-400">
                              {new Date(del.created_at).toLocaleString()}
                            </td>
                          </tr>
                        ))
                      )}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          )}

          {/* TAB 4: AI GOVERNANCE */}
          {activeTab === 'ai-governance' && (
            <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 space-y-6">
              <div>
                <h3 className="text-lg font-semibold text-slate-100">AI Gateway Data Governance Policy</h3>
                <p className="text-xs text-slate-400 mt-1">
                  Technical policy governing customer text dispatching to external LLM providers and data boundary enforcement.
                </p>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="p-4 bg-slate-950 border border-slate-800 rounded-lg space-y-2">
                  <h4 className="text-sm font-semibold text-emerald-400">Data Sent to AI Provider</h4>
                  <ul className="text-xs text-slate-300 space-y-1.5 list-disc list-inside">
                    <li>System prompt instructions configured for the AI Employee</li>
                    <li>User message prompt and thread conversation context</li>
                    <li>Retrieved RAG knowledge chunks matching semantic query</li>
                    <li>Sanitized memory preferences for personalized responses</li>
                  </ul>
                </div>

                <div className="p-4 bg-slate-950 border border-slate-800 rounded-lg space-y-2">
                  <h4 className="text-sm font-semibold text-rose-400">Data Excluded from AI Provider</h4>
                  <ul className="text-xs text-slate-300 space-y-1.5 list-disc list-inside">
                    <li>User password hashes and refresh token signatures</li>
                    <li>Enterprise connector access tokens and client secrets</li>
                    <li>Unrelated tenant documents, memories, or tasks</li>
                    <li>Internal infrastructure environment configurations and master keys</li>
                  </ul>
                </div>
              </div>

              <div className="p-4 bg-slate-950/60 border border-slate-800 rounded-lg text-xs text-slate-400">
                <span className="font-semibold text-slate-200 block mb-1">Third-Party Provider Disclaimer:</span>
                ATLAS cannot alter or inspect external LLM providers' internal data retention policies. Organizations may configure local or private AI providers via the AI Gateway abstraction if zero external transit is required.
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );
};
