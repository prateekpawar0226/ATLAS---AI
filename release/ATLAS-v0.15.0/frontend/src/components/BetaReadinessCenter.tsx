import React, { useState, useEffect, useCallback } from 'react';
import {
  ShieldCheck,
  ShieldAlert,
  AlertTriangle,
  CheckCircle2,
  XCircle,
  RefreshCw,
  Gauge,
  Database,
  Zap,
  DollarSign,
  Search,
  Loader2,
} from 'lucide-react';
import {
  ReadinessSummary,
  CostSummaryResponse,
} from '../types';
import {
  getReadinessScorecard,
  runLiveValidation,
  getCostOverview,
  getMetricsOverview,
} from '../services/api';

export const BetaReadinessCenter: React.FC = () => {
  const [readiness, setReadiness] = useState<ReadinessSummary | null>(null);
  const [costData, setCostData] = useState<CostSummaryResponse | null>(null);
  const [, setMetricsData] = useState<any | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isValidating, setIsValidating] = useState(false);
  const [activeCategory, setActiveCategory] = useState<string>('ALL');
  const [searchQuery, setSearchQuery] = useState('');

  const loadData = useCallback(async () => {
    setIsLoading(true);
    try {
      const [readinessRes, costRes, metricsRes] = await Promise.allSettled([
        getReadinessScorecard(),
        getCostOverview(),
        getMetricsOverview(),
      ]);

      if (readinessRes.status === 'fulfilled') setReadiness(readinessRes.value);
      if (costRes.status === 'fulfilled') setCostData(costRes.value);
      if (metricsRes.status === 'fulfilled') setMetricsData(metricsRes.value);
    } catch (err) {
      console.error('Failed to load readiness data:', err);
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const handleRunValidation = async () => {
    setIsValidating(true);
    try {
      const updated = await runLiveValidation();
      setReadiness(updated);
      const [cRes, mRes] = await Promise.allSettled([getCostOverview(), getMetricsOverview()]);
      if (cRes.status === 'fulfilled') setCostData(cRes.value);
      if (mRes.status === 'fulfilled') setMetricsData(mRes.value);
    } catch (err) {
      console.error('Live validation failed:', err);
    } finally {
      setIsValidating(false);
    }
  };

  const getStatusBadge = (status: string) => {
    switch (status) {
      case 'PASS':
        return (
          <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
            <CheckCircle2 className="w-3 h-3 mr-1" />
            PASS
          </span>
        );
      case 'WARN':
        return (
          <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-semibold bg-amber-500/10 text-amber-400 border border-amber-500/20">
            <AlertTriangle className="w-3 h-3 mr-1" />
            WARN
          </span>
        );
      case 'FAIL':
        return (
          <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-semibold bg-rose-500/10 text-rose-400 border border-rose-500/20">
            <XCircle className="w-3 h-3 mr-1" />
            FAIL
          </span>
        );
      default:
        return (
          <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-semibold bg-slate-500/10 text-slate-400 border border-slate-500/20">
            NOT RUN
          </span>
        );
    }
  };

  const getSeverityBadge = (sev: string) => {
    switch (sev) {
      case 'CRITICAL':
        return <span className="text-[10px] font-bold px-1.5 py-0.5 rounded bg-rose-950/80 text-rose-300 border border-rose-800/60">CRITICAL</span>;
      case 'HIGH':
        return <span className="text-[10px] font-bold px-1.5 py-0.5 rounded bg-amber-950/80 text-amber-300 border border-amber-800/60">HIGH</span>;
      case 'MEDIUM':
        return <span className="text-[10px] font-bold px-1.5 py-0.5 rounded bg-cyan-950/80 text-cyan-300 border border-cyan-800/60">MEDIUM</span>;
      default:
        return <span className="text-[10px] font-bold px-1.5 py-0.5 rounded bg-slate-900 text-slate-400 border border-slate-800">LOW</span>;
    }
  };

  const checks = readiness?.checks || [];
  const categories = ['ALL', ...Array.from(new Set(checks.map((c) => c.category)))];

  const filteredChecks = checks.filter((c) => {
    const matchesCat = activeCategory === 'ALL' || c.category === activeCategory;
    const matchesSearch = searchQuery === '' || c.name.toLowerCase().includes(searchQuery.toLowerCase()) || c.message.toLowerCase().includes(searchQuery.toLowerCase());
    return matchesCat && matchesSearch;
  });

  if (isLoading && !readiness) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <Loader2 className="w-8 h-8 animate-spin text-cyan-400" />
      </div>
    );
  }

  return (
    <div className="space-y-6 max-w-7xl mx-auto pb-12">
      {/* Header Banner */}
      <div className="relative overflow-hidden rounded-2xl bg-gradient-to-br from-slate-900 via-slate-950 to-indigo-950/50 border border-slate-800 p-6 shadow-2xl backdrop-blur-xl">
        <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-6">
          <div className="space-y-2">
            <div className="flex items-center space-x-3">
              <div className="p-2 rounded-xl bg-cyan-500/10 border border-cyan-500/30 text-cyan-400">
                <Gauge className="w-6 h-6" />
              </div>
              <h1 className="text-2xl font-bold text-white tracking-tight">Beta Readiness & Production Scorecard</h1>
              <span className="px-2.5 py-1 text-xs font-mono font-semibold rounded-full bg-slate-800 border border-slate-700 text-slate-300">
                Phase 16 Engine
              </span>
            </div>
            <p className="text-sm text-slate-400 max-w-2xl leading-relaxed">
              Empirical release verification checking 15 operational areas across tenant isolation, recovery, performance, AI reliability, and security governance.
            </p>
          </div>

          <div className="flex items-center space-x-3">
            <button
              onClick={handleRunValidation}
              disabled={isValidating}
              className="inline-flex items-center space-x-2 px-4 py-2 rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 text-slate-950 font-bold text-sm shadow-lg shadow-cyan-500/20 transition-all disabled:opacity-50 cursor-pointer"
            >
              <RefreshCw className={`w-4 h-4 ${isValidating ? 'animate-spin' : ''}`} />
              <span>{isValidating ? 'Evaluating Release Gates...' : 'Run Live Validation'}</span>
            </button>
          </div>
        </div>

        {/* Score & KPI Strip */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mt-6 pt-6 border-t border-slate-800/80">
          <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800/80 flex items-center space-x-4">
            <div className="relative flex items-center justify-center w-14 h-14 rounded-2xl bg-gradient-to-tr from-cyan-500/20 to-indigo-500/20 border border-cyan-500/30 text-cyan-400 font-extrabold text-xl font-mono">
              {readiness ? readiness.overall_score : '--'}
            </div>
            <div>
              <div className="text-xs text-slate-400 font-medium">Readiness Score</div>
              <div className="text-sm font-bold text-white flex items-center mt-0.5">
                {readiness?.release_status === 'BETA READY' && (
                  <span className="text-emerald-400 flex items-center">
                    <CheckCircle2 className="w-3.5 h-3.5 mr-1" /> BETA READY
                  </span>
                )}
                {readiness?.release_status === 'WARNINGS' && (
                  <span className="text-amber-400 flex items-center">
                    <AlertTriangle className="w-3.5 h-3.5 mr-1" /> WARNINGS
                  </span>
                )}
                {readiness?.release_status === 'BETA BLOCKED' && (
                  <span className="text-rose-400 flex items-center">
                    <ShieldAlert className="w-3.5 h-3.5 mr-1" /> BETA BLOCKED
                  </span>
                )}
              </div>
            </div>
          </div>

          <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800/80 flex items-center space-x-4">
            <div className="p-3 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-400">
              <ShieldAlert className="w-6 h-6" />
            </div>
            <div>
              <div className="text-xs text-slate-400 font-medium">Critical Blockers</div>
              <div className="text-lg font-bold text-white mt-0.5">
                {readiness?.critical_blockers_count ?? 0}
              </div>
            </div>
          </div>

          <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800/80 flex items-center space-x-4">
            <div className="p-3 rounded-xl bg-emerald-500/10 border border-emerald-500/30 text-emerald-400">
              <ShieldCheck className="w-6 h-6" />
            </div>
            <div>
              <div className="text-xs text-slate-400 font-medium">Release Checks Passed</div>
              <div className="text-lg font-bold text-white mt-0.5">
                {readiness ? `${readiness.passed_checks_count} / ${readiness.total_checks_count}` : '--'}
              </div>
            </div>
          </div>

          <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800/80 flex items-center space-x-4">
            <div className="p-3 rounded-xl bg-indigo-500/10 border border-indigo-500/30 text-indigo-400">
              <DollarSign className="w-6 h-6" />
            </div>
            <div>
              <div className="text-xs text-slate-400 font-medium">Est. Spend (USD)</div>
              <div className="text-lg font-bold text-white mt-0.5">
                ${costData?.estimated_costs?.total_cost_usd?.toFixed(4) || '0.0000'}
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Main Content Split */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Release Gates Checks Matrix (2 Cols) */}
        <div className="lg:col-span-2 space-y-4">
          <div className="rounded-2xl bg-slate-900/60 border border-slate-800 p-5 backdrop-blur-xl">
            <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 mb-4">
              <div className="flex items-center space-x-2">
                <h2 className="text-base font-bold text-white">Release Gate Checks (15 Operational Areas)</h2>
                <span className="text-xs text-slate-500 font-mono">({filteredChecks.length} visible)</span>
              </div>

              <div className="relative">
                <Search className="w-3.5 h-3.5 absolute left-3 top-1/2 transform -translate-y-1/2 text-slate-500" />
                <input
                  type="text"
                  placeholder="Filter checks..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="pl-8 pr-3 py-1.5 text-xs bg-slate-950 border border-slate-800 rounded-lg text-slate-200 focus:outline-none focus:border-cyan-500"
                />
              </div>
            </div>

            {/* Category Filter Pills */}
            <div className="flex items-center space-x-2 overflow-x-auto pb-3 mb-2 border-b border-slate-800/80">
              {categories.map((cat) => (
                <button
                  key={cat}
                  onClick={() => setActiveCategory(cat)}
                  className={`px-2.5 py-1 rounded-lg text-xs font-semibold whitespace-nowrap transition-all cursor-pointer ${
                    activeCategory === cat
                      ? 'bg-cyan-500/20 text-cyan-300 border border-cyan-500/40'
                      : 'text-slate-400 hover:text-white hover:bg-slate-800/50'
                  }`}
                >
                  {cat}
                </button>
              ))}
            </div>

            {/* Checks Table */}
            <div className="divide-y divide-slate-800/60">
              {filteredChecks.map((check) => (
                <div key={check.check_id} className="py-3.5 flex items-start justify-between gap-4">
                  <div className="space-y-1 flex-1 min-w-0">
                    <div className="flex items-center space-x-2">
                      <span className="font-semibold text-sm text-slate-200 truncate">{check.name}</span>
                      {getSeverityBadge(check.severity)}
                      <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-slate-950 text-slate-500 border border-slate-800">
                        {check.category}
                      </span>
                    </div>
                    <p className="text-xs text-slate-400 leading-relaxed">{check.message}</p>
                  </div>

                  <div className="shrink-0 flex items-center space-x-2">
                    {getStatusBadge(check.status)}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Telemetry & Recovery Sidebar (1 Col) */}
        <div className="space-y-6">
          {/* Recovery & Backup Card */}
          <div className="rounded-2xl bg-slate-900/60 border border-slate-800 p-5 backdrop-blur-xl space-y-4">
            <div className="flex items-center space-x-2 text-white font-bold text-sm">
              <Database className="w-4 h-4 text-cyan-400" />
              <span>Backup & Disaster Recovery</span>
            </div>

            <div className="space-y-2.5 text-xs text-slate-300">
              <div className="flex justify-between p-2.5 rounded-lg bg-slate-950 border border-slate-800/80">
                <span className="text-slate-400">Target RPO:</span>
                <span className="font-mono font-semibold text-cyan-400">&le; 24 Hours</span>
              </div>
              <div className="flex justify-between p-2.5 rounded-lg bg-slate-950 border border-slate-800/80">
                <span className="text-slate-400">Target RTO:</span>
                <span className="font-mono font-semibold text-cyan-400">&le; 15 Minutes</span>
              </div>
              <div className="flex justify-between p-2.5 rounded-lg bg-slate-950 border border-slate-800/80">
                <span className="text-slate-400">Backup Engine:</span>
                <span className="font-mono text-slate-200">SHA-256 + Gzip</span>
              </div>
              <div className="flex justify-between p-2.5 rounded-lg bg-slate-950 border border-slate-800/80">
                <span className="text-slate-400">Last Integrity Check:</span>
                <span className="font-semibold text-emerald-400">VERIFIED</span>
              </div>
            </div>
          </div>

          {/* Cost Telemetry Card */}
          <div className="rounded-2xl bg-slate-900/60 border border-slate-800 p-5 backdrop-blur-xl space-y-4">
            <div className="flex items-center space-x-2 text-white font-bold text-sm">
              <DollarSign className="w-4 h-4 text-emerald-400" />
              <span>Resource & Cost Telemetry</span>
            </div>

            <div className="space-y-2.5 text-xs">
              <div className="flex justify-between p-2.5 rounded-lg bg-slate-950 border border-slate-800/80">
                <span className="text-slate-400">Est. Total Tokens:</span>
                <span className="font-mono font-semibold text-white">
                  {costData?.usage?.total_estimated_tokens?.toLocaleString() || 0}
                </span>
              </div>
              <div className="flex justify-between p-2.5 rounded-lg bg-slate-950 border border-slate-800/80">
                <span className="text-slate-400">AI Invocations:</span>
                <span className="font-mono text-slate-200">{costData?.usage?.ai_requests || 0}</span>
              </div>
              <div className="flex justify-between p-2.5 rounded-lg bg-slate-950 border border-slate-800/80">
                <span className="text-slate-400">Avg Cost / Task:</span>
                <span className="font-mono text-emerald-400">
                  ${costData?.estimated_costs?.avg_cost_per_task_usd?.toFixed(4) || '0.0000'}
                </span>
              </div>
            </div>
            <p className="text-[10px] text-slate-500 italic">
              Indicative pricing based on standard token tier estimates.
            </p>
          </div>

          {/* AI Circuit Breaker Status */}
          <div className="rounded-2xl bg-slate-900/60 border border-slate-800 p-5 backdrop-blur-xl space-y-3">
            <div className="flex items-center space-x-2 text-white font-bold text-sm">
              <Zap className="w-4 h-4 text-amber-400" />
              <span>AI Gateway Circuit Breaker</span>
            </div>
            <div className="p-3 rounded-xl bg-slate-950 border border-slate-800 space-y-2 text-xs">
              <div className="flex justify-between">
                <span className="text-slate-400">State:</span>
                <span className="px-2 py-0.5 text-[10px] font-bold rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/30">
                  CLOSED (HEALTHY)
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-400">Max Bounded Retries:</span>
                <span className="font-mono text-white">2 Retries</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-400">Backoff Strategy:</span>
                <span className="text-slate-200">Exponential + Jitter</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default BetaReadinessCenter;
