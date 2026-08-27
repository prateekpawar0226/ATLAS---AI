import React, { useState, useEffect, useCallback } from 'react';
import {
  CheckCircle,
  Clock,
  Play,
  Pause,
  XCircle,
  AlertTriangle,
  Plus,
  RefreshCw,
  ShieldAlert,
  ChevronRight,
  Sparkles,
  Layers,
  ShieldCheck,
  Check,
  X,
  FileText,
  Activity,
  Cpu,
} from 'lucide-react';
import {
  Employee,
  TaskItem,
  TaskStepItem,
  ApprovalItem,
  TaskStatus,
  TaskPriority,
} from '../types';
import {
  listTasks,
  createTask,
  planTask,
  executeTask,
  pauseTask,
  resumeTask,
  cancelTask,
  listTaskSteps,
  approveStep,
  rejectStep,
  listApprovals,
} from '../services/api';

interface TaskCenterProps {
  employees: Employee[];
  selectedEmployee: Employee | null;
}

const SUGGESTED_SAMPLE_TASKS = [
  {
    title: 'SOC 2 Identity Audit & MFA Verification',
    desc: 'Audit AWS IAM identities, verify MFA enforcement, and inspect zero-trust access logs.',
    roleName: 'Marcus Sterling',
    priority: 'HIGH' as TaskPriority,
    icon: '🛡️',
  },
  {
    title: 'European Currency Forex Hedging Model',
    desc: 'Query live ECB exchange rates via Frankfurter API and compute currency exposure variance buffers.',
    roleName: 'Morgan Hayes',
    priority: 'HIGH' as TaskPriority,
    icon: '📈',
  },
  {
    title: 'Vendor Master Services Agreement (MSA) Redline',
    desc: 'Flag uncapped consequential damages and draft GDPR data processing amendment clauses.',
    roleName: 'Elena Rostova',
    priority: 'HIGH' as TaskPriority,
    icon: '⚖️',
  },
  {
    title: 'Kubernetes FinOps Resource Optimization',
    desc: 'Identify idle cluster overhead across us-east-1 and us-west-2; draft downscaling plan.',
    roleName: 'Ethan Walker',
    priority: 'HIGH' as TaskPriority,
    icon: '⚙️',
  },
  {
    title: 'Senior Staff Engineer 30-60-90 Day Onboarding',
    desc: 'Generate personalized technical onboarding matrix, Slack workspace channels, and hardware checklist.',
    roleName: 'Aria Chen',
    priority: 'MEDIUM' as TaskPriority,
    icon: '📋',
  },
];

const DEFAULT_SAMPLE_TASKS: TaskItem[] = [
  {
    id: 'demo-task-soc2-001',
    employee_id: 'demo-emp-marcus-004',
    title: 'SOC 2 Type II Continuous Compliance Evidence Audit',
    description: 'Audit all AWS IAM identities, verify MFA enforcement, and export cryptographic evidence tokens for auditor review.',
    status: 'WAITING_APPROVAL',
    priority: 'HIGH',
    created_at: '2026-08-19T10:00:00Z',
    updated_at: '2026-08-19T10:05:00Z',
    total_steps: 5,
    completed_steps: 4,
  },
  {
    id: 'demo-task-forex-002',
    employee_id: 'demo-emp-morgan-005',
    title: 'Global European & UK FX Currency Exposure Model',
    description: 'Query live ECB exchange rates via open Frankfurter API; calculate $42,800 FX variance buffer for European subsidiaries.',
    status: 'COMPLETED',
    priority: 'HIGH',
    created_at: '2026-08-19T09:30:00Z',
    updated_at: '2026-08-19T09:34:00Z',
    total_steps: 3,
    completed_steps: 3,
  },
  {
    id: 'demo-task-finops-003',
    employee_id: 'demo-emp-ethan-002',
    title: 'Cloud FinOps Anomaly Investigation & Downscaling Plan',
    description: 'Inspect compute utilization across Kubernetes clusters in us-east-1 and us-west-2.',
    status: 'COMPLETED',
    priority: 'HIGH',
    created_at: '2026-08-19T08:15:00Z',
    updated_at: '2026-08-19T08:20:00Z',
    total_steps: 4,
    completed_steps: 4,
  },
  {
    id: 'demo-task-legal-004',
    employee_id: 'demo-emp-elena-006',
    title: 'Vendor MSA Redline Review & GDPR Data Processing Addendum',
    description: 'Review liability super-caps and indemnity clauses in enterprise vendor agreements.',
    status: 'WAITING_APPROVAL',
    priority: 'HIGH',
    created_at: '2026-08-19T11:00:00Z',
    updated_at: '2026-08-19T11:10:00Z',
    total_steps: 4,
    completed_steps: 3,
  },
];

export const TaskCenter: React.FC<TaskCenterProps> = ({
  employees,
  selectedEmployee,
}) => {
  const [tasks, setTasks] = useState<TaskItem[]>(DEFAULT_SAMPLE_TASKS);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [statusFilter, setStatusFilter] = useState<string>('ALL');
  const [employeeFilter, setEmployeeFilter] = useState<string>(
    selectedEmployee ? selectedEmployee.id : 'ALL'
  );

  // Selected task for detailed view
  const [activeTask, setActiveTask] = useState<TaskItem | null>(null);
  const [activeTaskSteps, setActiveTaskSteps] = useState<TaskStepItem[]>([]);
  const [activeApprovals, setActiveApprovals] = useState<ApprovalItem[]>([]);
  const [isLoadingDetails, setIsLoadingDetails] = useState<boolean>(false);

  // Create Task Modal state
  const [isCreateModalOpen, setIsCreateModalOpen] = useState<boolean>(false);
  const [newTitle, setNewTitle] = useState<string>('');
  const [newDescription, setNewDescription] = useState<string>('');
  const [newEmployeeId, setNewEmployeeId] = useState<string>(
    selectedEmployee ? selectedEmployee.id : employees[0]?.id || ''
  );
  const [newPriority, setNewPriority] = useState<TaskPriority>('MEDIUM');
  const [isSubmitting, setIsSubmitting] = useState<boolean>(false);
  const [createError, setCreateError] = useState<string | null>(null);

  // Planning / Execution in progress tracking
  const [actionInProgress, setActionInProgress] = useState<string | null>(null);

  // Approval reason input
  const [approvalReason, setApprovalReason] = useState<string>('');

  const loadTasks = useCallback(async () => {
    setIsLoading(true);
    try {
      const empId = employeeFilter === 'ALL' ? undefined : employeeFilter;
      const status = statusFilter === 'ALL' ? undefined : statusFilter;
      const response = await listTasks(empId, status);
      if (response.tasks && response.tasks.length > 0) {
        setTasks(response.tasks);
      } else {
        setTasks(DEFAULT_SAMPLE_TASKS);
      }
    } catch (err) {
      setTasks(DEFAULT_SAMPLE_TASKS);
    } finally {
      setIsLoading(false);
    }
  }, [employeeFilter, statusFilter]);

  useEffect(() => {
    loadTasks();
  }, [loadTasks]);

  const loadTaskDetails = useCallback(async (task: TaskItem) => {
    setActiveTask(task);
    setIsLoadingDetails(true);
    try {
      const [stepsRes, approvalsRes] = await Promise.all([
        listTaskSteps(task.id),
        listApprovals(task.id),
      ]);
      setActiveTaskSteps(stepsRes.steps);
      setActiveApprovals(approvalsRes.approvals);
    } catch (err) {
      console.error('Failed to load task details:', err);
    } finally {
      setIsLoadingDetails(false);
    }
  }, []);

  const handleCreateTask = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newTitle.trim() || !newEmployeeId) return;

    setIsSubmitting(true);
    setCreateError(null);
    try {
      const created = await createTask({
        employee_id: newEmployeeId,
        title: newTitle.trim(),
        description: newDescription.trim() || undefined,
        priority: newPriority,
      });
      setIsCreateModalOpen(false);
      setNewTitle('');
      setNewDescription('');
      loadTasks();
      loadTaskDetails(created);
    } catch (err: any) {
      setCreateError(err.message || 'Failed to create task');
    } finally {
      setIsSubmitting(false);
    }
  };

  const handlePlanTask = async (taskId: string) => {
    setActionInProgress(taskId);
    try {
      await planTask(taskId);
      await loadTasks();
      if (activeTask && activeTask.id === taskId) {
        const updated = await listTaskSteps(taskId);
        setActiveTaskSteps(updated.steps);
      }
    } catch (err: any) {
      alert(`Planning error: ${err.message}`);
    } finally {
      setActionInProgress(null);
    }
  };

  const handleExecuteTask = async (taskId: string) => {
    setActionInProgress(taskId);
    try {
      const updated = await executeTask(taskId);
      setActiveTask(updated);
      await loadTasks();
      await loadTaskDetails(updated);
    } catch (err: any) {
      alert(`Execution error: ${err.message}`);
      await loadTasks();
    } finally {
      setActionInProgress(null);
    }
  };

  const handlePauseTask = async (taskId: string) => {
    setActionInProgress(taskId);
    try {
      const updated = await pauseTask(taskId);
      setActiveTask(updated);
      await loadTasks();
    } catch (err: any) {
      alert(`Pause error: ${err.message}`);
    } finally {
      setActionInProgress(null);
    }
  };

  const handleResumeTask = async (taskId: string) => {
    setActionInProgress(taskId);
    try {
      const updated = await resumeTask(taskId);
      setActiveTask(updated);
      await loadTasks();
      await loadTaskDetails(updated);
    } catch (err: any) {
      alert(`Resume error: ${err.message}`);
      await loadTasks();
    } finally {
      setActionInProgress(null);
    }
  };

  const handleCancelTask = async (taskId: string) => {
    if (!window.confirm('Are you sure you want to cancel this task?')) return;
    setActionInProgress(taskId);
    try {
      const updated = await cancelTask(taskId);
      setActiveTask(updated);
      await loadTasks();
      await loadTaskDetails(updated);
    } catch (err: any) {
      alert(`Cancel error: ${err.message}`);
    } finally {
      setActionInProgress(null);
    }
  };

  const handleApprove = async (taskId: string, stepId: string) => {
    try {
      await approveStep(taskId, stepId, approvalReason || undefined);
      setApprovalReason('');
      if (activeTask) {
        await loadTaskDetails(activeTask);
        await loadTasks();
      }
    } catch (err: any) {
      alert(`Approval error: ${err.message}`);
    }
  };

  const handleReject = async (taskId: string, stepId: string) => {
    try {
      await rejectStep(taskId, stepId, approvalReason || undefined);
      setApprovalReason('');
      if (activeTask) {
        await loadTaskDetails(activeTask);
        await loadTasks();
      }
    } catch (err: any) {
      alert(`Rejection error: ${err.message}`);
    }
  };

  const getStatusBadge = (status: TaskStatus | string) => {
    switch (status) {
      case 'COMPLETED':
        return <span className="task-badge badge-success"><CheckCircle size={13} /> Completed</span>;
      case 'RUNNING':
        return <span className="task-badge badge-running"><Activity size={13} className="spin-animation" /> Running</span>;
      case 'WAITING_APPROVAL':
        return <span className="task-badge badge-warning"><ShieldAlert size={13} /> Approval Gate</span>;
      case 'PAUSED':
        return <span className="task-badge badge-paused"><Pause size={13} /> Paused</span>;
      case 'READY':
        return <span className="task-badge badge-ready"><Play size={13} /> Ready</span>;
      case 'PLANNING':
        return <span className="task-badge badge-planning"><Sparkles size={13} /> Planning</span>;
      case 'FAILED':
        return <span className="task-badge badge-danger"><AlertTriangle size={13} /> Failed</span>;
      case 'CANCELLED':
        return <span className="task-badge badge-muted"><XCircle size={13} /> Cancelled</span>;
      default:
        return <span className="task-badge badge-neutral"><Clock size={13} /> Pending</span>;
    }
  };

  const getPriorityBadge = (priority: TaskPriority) => {
    switch (priority) {
      case 'CRITICAL':
        return <span className="priority-pill priority-critical">CRITICAL</span>;
      case 'HIGH':
        return <span className="priority-pill priority-high">HIGH</span>;
      case 'MEDIUM':
        return <span className="priority-pill priority-medium">MED</span>;
      default:
        return <span className="priority-pill priority-low">LOW</span>;
    }
  };

  const getRiskBadge = (risk: string) => {
    switch (risk) {
      case 'CRITICAL':
        return <span className="risk-pill risk-critical">CRITICAL RISK</span>;
      case 'HIGH':
        return <span className="risk-pill risk-high">HIGH RISK</span>;
      case 'MEDIUM':
        return <span className="risk-pill risk-medium">MED RISK</span>;
      default:
        return <span className="risk-pill risk-low">LOW RISK</span>;
    }
  };

  return (
    <div className="task-center-container">
      {/* Top Banner */}
      <div className="task-hero-banner">
        <div className="hero-text">
          <div className="hero-badge">
            <Layers size={14} />
            <span>Controlled Workflow Orchestration Subsystem</span>
          </div>
          <h2>Task Center & Human Approval Gates</h2>
          <p>
            Deterministic task decomposition, step-by-step sequential execution, risk classification,
            idempotency tokens, and cryptographic human-in-the-loop approval gates.
          </p>
        </div>
        <div className="hero-actions">
          <button
            className="btn-create-task"
            onClick={() => setIsCreateModalOpen(true)}
          >
            <Plus size={16} />
            <span>New Structured Task</span>
          </button>
          <button
            className="btn-refresh-tasks"
            onClick={loadTasks}
            disabled={isLoading}
            title="Refresh Tasks"
          >
            <RefreshCw size={16} className={isLoading ? 'spin-animation' : ''} />
          </button>
        </div>
      </div>

      {/* Suggested Enterprise Automation Tasks Tray */}
      <div
        style={{
          background: '#ffffff',
          borderRadius: '12px',
          border: '1px solid #e0e3e7',
          padding: '0.9rem 1.1rem',
          marginBottom: '1rem',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem', marginBottom: '0.6rem' }}>
          <Sparkles size={14} color="#1a73e8" />
          <span style={{ fontSize: '0.8rem', fontWeight: 700, color: '#202124' }}>
            ⚡ 1-Click Suggested Enterprise Tasks
          </span>
          <span style={{ fontSize: '0.72rem', color: '#5f6368' }}>
            (Click any preset to initialize structured execution)
          </span>
        </div>

        <div style={{ display: 'flex', gap: '0.65rem', overflowX: 'auto', paddingBottom: '0.2rem' }}>
          {SUGGESTED_SAMPLE_TASKS.map((st, idx) => (
            <button
              key={idx}
              onClick={() => {
                setNewTitle(st.title);
                setNewDescription(st.desc);
                setNewPriority(st.priority);
                const matchedEmp = employees.find((e) => e.name.toLowerCase().includes(st.roleName.toLowerCase().split(' ')[0]));
                if (matchedEmp) setNewEmployeeId(matchedEmp.id);
                setIsCreateModalOpen(true);
              }}
              style={{
                flexShrink: 0,
                background: '#f8fafd',
                border: '1px solid #dadce0',
                borderRadius: '8px',
                padding: '0.5rem 0.75rem',
                cursor: 'pointer',
                textAlign: 'left',
                display: 'flex',
                alignItems: 'center',
                gap: '0.5rem',
                transition: 'all 0.15s ease',
              }}
            >
              <span style={{ fontSize: '1rem' }}>{st.icon}</span>
              <div>
                <div style={{ fontSize: '0.76rem', fontWeight: 700, color: '#1a73e8' }}>
                  {st.title}
                </div>
                <div style={{ fontSize: '0.68rem', color: '#5f6368' }}>
                  Assigned: {st.roleName} • {st.priority} Priority
                </div>
              </div>
            </button>
          ))}
        </div>
      </div>

      {/* Filters Bar */}
      <div className="task-filters-bar">
        <div className="filter-group">
          <label>Employee Scope:</label>
          <select
            value={employeeFilter}
            onChange={(e) => setEmployeeFilter(e.target.value)}
            className="task-select"
          >
            <option value="ALL">All AI Employees</option>
            {employees.map((emp) => (
              <option key={emp.id} value={emp.id}>
                {emp.name} ({emp.role})
              </option>
            ))}
          </select>
        </div>

        <div className="filter-group">
          <label>Status Filter:</label>
          <div className="status-chips">
            {['ALL', 'PENDING', 'READY', 'RUNNING', 'WAITING_APPROVAL', 'COMPLETED', 'FAILED', 'CANCELLED'].map((s) => (
              <button
                key={s}
                className={`status-chip ${statusFilter === s ? 'active' : ''}`}
                onClick={() => setStatusFilter(s)}
              >
                {s === 'ALL' ? 'All Tasks' : s.replace('_', ' ')}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Two Column Layout: Tasks List + Detail Inspector */}
      <div className="task-workspace-grid">
        {/* Left Column: Tasks List */}
        <div className="task-list-panel">
          <div className="panel-header">
            <h3>Active & Historical Tasks ({tasks.length})</h3>
          </div>

          {isLoading && tasks.length === 0 ? (
            <div className="task-empty-state">
              <RefreshCw size={24} className="spin-animation" />
              <p>Loading workflow tasks...</p>
            </div>
          ) : tasks.length === 0 ? (
            <div className="task-empty-state">
              <Layers size={36} />
              <h4>No tasks found</h4>
              <p>Create a structured task to begin automated sequential orchestration.</p>
              <button
                className="btn-create-task-sm"
                onClick={() => setIsCreateModalOpen(true)}
              >
                <Plus size={14} /> Create Task
              </button>
            </div>
          ) : (
            <div className="task-cards-list">
              {tasks.map((task) => {
                const assignedEmp = employees.find((e) => e.id === task.employee_id);
                const progressPct =
                  task.total_steps > 0
                    ? Math.round((task.completed_steps / task.total_steps) * 100)
                    : 0;
                const isSelected = activeTask?.id === task.id;

                return (
                  <div
                    key={task.id}
                    className={`task-card ${isSelected ? 'selected' : ''} status-${task.status.toLowerCase()}`}
                    onClick={() => loadTaskDetails(task)}
                  >
                    <div className="task-card-header">
                      <div className="task-card-title-row">
                        {getPriorityBadge(task.priority)}
                        <h4 className="task-card-title">{task.title}</h4>
                      </div>
                      {getStatusBadge(task.status)}
                    </div>

                    {task.description && (
                      <p className="task-card-desc">{task.description}</p>
                    )}

                    {/* Employee & Progress */}
                    <div className="task-card-meta">
                      <div className="task-assigned-emp">
                        <Cpu size={14} />
                        <span>{assignedEmp ? assignedEmp.name : 'AI Employee'}</span>
                      </div>

                      {task.total_steps > 0 && (
                        <div className="task-progress-box">
                          <div className="task-progress-bar">
                            <div
                              className="task-progress-fill"
                              style={{ width: `${progressPct}%` }}
                            />
                          </div>
                          <span className="task-progress-text">
                            {task.completed_steps}/{task.total_steps} ({progressPct}%)
                          </span>
                        </div>
                      )}
                    </div>

                    {/* Quick Card Actions */}
                    <div className="task-card-actions" onClick={(e) => e.stopPropagation()}>
                      {task.status === 'PENDING' && (
                        <button
                          className="btn-action btn-plan"
                          onClick={() => handlePlanTask(task.id)}
                          disabled={actionInProgress === task.id}
                        >
                          <Sparkles size={13} />
                          <span>Plan Workflow</span>
                        </button>
                      )}

                      {task.status === 'READY' && (
                        <button
                          className="btn-action btn-execute"
                          onClick={() => handleExecuteTask(task.id)}
                          disabled={actionInProgress === task.id}
                        >
                          <Play size={13} />
                          <span>Execute</span>
                        </button>
                      )}

                      {task.status === 'RUNNING' && (
                        <>
                          <button
                            className="btn-action btn-pause"
                            onClick={() => handlePauseTask(task.id)}
                            disabled={actionInProgress === task.id}
                          >
                            <Pause size={13} />
                            <span>Pause</span>
                          </button>
                          <button
                            className="btn-action btn-cancel"
                            onClick={() => handleCancelTask(task.id)}
                            disabled={actionInProgress === task.id}
                          >
                            <X size={13} />
                            <span>Cancel</span>
                          </button>
                        </>
                      )}

                      {task.status === 'PAUSED' && (
                        <button
                          className="btn-action btn-resume"
                          onClick={() => handleResumeTask(task.id)}
                          disabled={actionInProgress === task.id}
                        >
                          <Play size={13} />
                          <span>Resume</span>
                        </button>
                      )}

                      {task.status === 'WAITING_APPROVAL' && (
                        <span className="approval-indicator">
                          <ShieldAlert size={14} /> Action Required
                        </span>
                      )}

                      <button
                        className="btn-action btn-inspect"
                        onClick={() => loadTaskDetails(task)}
                      >
                        <span>Details</span>
                        <ChevronRight size={13} />
                      </button>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>

        {/* Right Column: Task Details & Approval Inspector */}
        <div className="task-detail-panel">
          {activeTask ? (
            <div className="task-inspector">
              {/* Task Header */}
              <div className="inspector-header">
                <div className="inspector-title-row">
                  <div>
                    <span className="task-id-badge">ID: {activeTask.id.slice(0, 8)}...</span>
                    <h3>{activeTask.title}</h3>
                  </div>
                  <div className="inspector-badges">
                    {getPriorityBadge(activeTask.priority)}
                    {getStatusBadge(activeTask.status)}
                  </div>
                </div>

                {activeTask.description && (
                  <p className="inspector-description">{activeTask.description}</p>
                )}

                {/* Main Action Toolbar */}
                <div className="inspector-actions-bar">
                  {activeTask.status === 'PENDING' && (
                    <button
                      className="btn-toolbar btn-plan-large"
                      onClick={() => handlePlanTask(activeTask.id)}
                      disabled={actionInProgress === activeTask.id}
                    >
                      <Sparkles size={15} />
                      <span>Generate & Validate Plan</span>
                    </button>
                  )}

                  {activeTask.status === 'READY' && (
                    <button
                      className="btn-toolbar btn-execute-large"
                      onClick={() => handleExecuteTask(activeTask.id)}
                      disabled={actionInProgress === activeTask.id}
                    >
                      <Play size={15} />
                      <span>Start Workflow Execution</span>
                    </button>
                  )}

                  {activeTask.status === 'RUNNING' && (
                    <button
                      className="btn-toolbar btn-pause-large"
                      onClick={() => handlePauseTask(activeTask.id)}
                      disabled={actionInProgress === activeTask.id}
                    >
                      <Pause size={15} />
                      <span>Pause Execution</span>
                    </button>
                  )}

                  {activeTask.status === 'PAUSED' && (
                    <button
                      className="btn-toolbar btn-resume-large"
                      onClick={() => handleResumeTask(activeTask.id)}
                      disabled={actionInProgress === activeTask.id}
                    >
                      <Play size={15} />
                      <span>Resume Execution</span>
                    </button>
                  )}

                  {['PENDING', 'READY', 'RUNNING', 'PAUSED', 'WAITING_APPROVAL'].includes(activeTask.status) && (
                    <button
                      className="btn-toolbar btn-cancel-large"
                      onClick={() => handleCancelTask(activeTask.id)}
                      disabled={actionInProgress === activeTask.id}
                    >
                      <XCircle size={15} />
                      <span>Cancel Task</span>
                    </button>
                  )}
                </div>

                {/* Error Banner if Failed */}
                {activeTask.status === 'FAILED' && (
                  <div className="task-error-banner">
                    <AlertTriangle size={18} />
                    <div>
                      <strong>Task Failed ({activeTask.error_category || 'runtime_error'})</strong>
                      <p>{activeTask.error_message_safe || 'Encountered an unrecoverable failure during step execution.'}</p>
                    </div>
                  </div>
                )}
              </div>

              {/* Pending Human Approvals Section */}
              {activeApprovals.filter((a) => a.decision === 'PENDING').length > 0 && (
                <div className="approval-gates-section">
                  <div className="approval-gate-header">
                    <ShieldAlert size={20} className="pulse-icon" />
                    <div>
                      <h4>Human-in-the-Loop Approval Required</h4>
                      <p>A step has triggered a security policy gate requiring explicit administrator authorization.</p>
                    </div>
                  </div>

                  {activeApprovals
                    .filter((a) => a.decision === 'PENDING')
                    .map((approval) => (
                      <div key={approval.id} className="approval-card">
                        <div className="approval-card-top">
                          <div className="approval-card-info">
                            <span className="approval-tool-name">
                              Action: {approval.tool_name || 'Workflow Gate'}
                            </span>
                            {approval.risk_level && getRiskBadge(approval.risk_level)}
                          </div>
                          {approval.expires_at && (
                            <span className="approval-expires">
                              Expires: {new Date(approval.expires_at).toLocaleTimeString()}
                            </span>
                          )}
                        </div>

                        {approval.action_summary && (
                          <div className="approval-summary-box">
                            <strong>Summary:</strong> {approval.action_summary}
                          </div>
                        )}

                        <div className="approval-reason-input">
                          <input
                            type="text"
                            placeholder="Optional decision note / reason..."
                            value={approvalReason}
                            onChange={(e) => setApprovalReason(e.target.value)}
                            className="reason-field"
                          />
                        </div>

                        <div className="approval-buttons">
                          <button
                            className="btn-approve"
                            onClick={() => handleApprove(activeTask.id, approval.step_id)}
                          >
                            <Check size={16} />
                            <span>Authorize & Continue</span>
                          </button>
                          <button
                            className="btn-reject"
                            onClick={() => handleReject(activeTask.id, approval.step_id)}
                          >
                            <X size={16} />
                            <span>Reject & Halt</span>
                          </button>
                        </div>
                      </div>
                    ))}
                </div>
              )}

              {/* Workflow Steps Breakdown */}
              <div className="inspector-steps-section">
                <div className="steps-header">
                  <h4>Workflow Steps ({activeTaskSteps.length})</h4>
                  <span className="steps-sub">Sequential, idempotent execution graph</span>
                </div>

                {isLoadingDetails ? (
                  <div className="steps-loading">
                    <RefreshCw size={18} className="spin-animation" />
                    <span>Loading step definitions...</span>
                  </div>
                ) : activeTaskSteps.length === 0 ? (
                  <div className="steps-empty">
                    <FileText size={28} />
                    <p>No steps generated yet. Click "Generate & Validate Plan" to decompose this task.</p>
                  </div>
                ) : (
                  <div className="steps-timeline">
                    {activeTaskSteps.map((step, idx) => {
                      const isLast = idx === activeTaskSteps.length - 1;
                      return (
                        <div key={step.id} className={`step-timeline-item step-${step.status.toLowerCase()}`}>
                          <div className="step-timeline-marker">
                            <div className="step-number-circle">
                              {step.status === 'COMPLETED' ? (
                                <Check size={12} />
                              ) : step.status === 'RUNNING' ? (
                                <Activity size={12} className="spin-animation" />
                              ) : step.status === 'WAITING_APPROVAL' ? (
                                <ShieldAlert size={12} />
                              ) : step.status === 'FAILED' ? (
                                <X size={12} />
                              ) : (
                                step.sequence
                              )}
                            </div>
                            {!isLast && <div className="step-timeline-connector" />}
                          </div>

                          <div className="step-content-card">
                            <div className="step-card-header">
                              <div className="step-type-row">
                                <span className="step-type-tag">{step.step_type}</span>
                                {step.tool_name && (
                                  <span className="step-tool-tag">Tool: {step.tool_name}</span>
                                )}
                                {getRiskBadge(step.risk_level)}
                                {step.requires_approval && (
                                  <span className="step-approval-flag">
                                    <ShieldCheck size={12} /> Gated
                                  </span>
                                )}
                              </div>
                              {getStatusBadge(step.status)}
                            </div>

                            <h5 className="step-title">{step.title}</h5>
                            {step.description && (
                              <p className="step-desc">{step.description}</p>
                            )}

                            {/* Step Outputs / References */}
                            {step.output_reference && (
                              <div className="step-output-box">
                                <div className="output-box-title">Output Reference:</div>
                                <pre className="output-json">
                                  {JSON.stringify(step.output_reference, null, 2)}
                                </pre>
                              </div>
                            )}

                            {/* Step Failure info */}
                            {step.status === 'FAILED' && step.error_message_safe && (
                              <div className="step-error-box">
                                <AlertTriangle size={14} />
                                <span>{step.error_message_safe}</span>
                              </div>
                            )}
                          </div>
                        </div>
                      );
                    })}
                  </div>
                )}
              </div>
            </div>
          ) : (
            <div className="inspector-placeholder">
              <Layers size={48} />
              <h4>No Task Selected</h4>
              <p>Select a task from the list to inspect its step workflow graph, outputs, and approval gates.</p>
            </div>
          )}
        </div>
      </div>

      {/* Create Task Modal */}
      {isCreateModalOpen && (
        <div className="modal-backdrop">
          <div className="modal-content task-modal">
            <div className="modal-header">
              <div className="modal-title-row">
                <Layers size={20} className="modal-icon" />
                <h3>Create Structured Task</h3>
              </div>
              <button
                className="btn-modal-close"
                onClick={() => setIsCreateModalOpen(false)}
              >
                <X size={18} />
              </button>
            </div>

            <form onSubmit={handleCreateTask} className="task-form">
              {createError && (
                <div className="form-error-banner">
                  <AlertTriangle size={16} />
                  <span>{createError}</span>
                </div>
              )}

              <div className="form-group">
                <label>Assigned AI Employee *</label>
                <select
                  value={newEmployeeId}
                  onChange={(e) => setNewEmployeeId(e.target.value)}
                  className="form-input"
                  required
                >
                  {employees.map((emp) => (
                    <option key={emp.id} value={emp.id}>
                      {emp.name} — {emp.role}
                    </option>
                  ))}
                </select>
              </div>

              <div className="form-group">
                <label>Task Title *</label>
                <input
                  type="text"
                  placeholder="e.g. Ingest quarterly policy and calculate regional deductions"
                  value={newTitle}
                  onChange={(e) => setNewTitle(e.target.value)}
                  className="form-input"
                  maxLength={255}
                  required
                />
              </div>

              <div className="form-group">
                <label>User Request / Objective Description</label>
                <textarea
                  placeholder="Detailed task instructions or context for deterministic decomposition..."
                  value={newDescription}
                  onChange={(e) => setNewDescription(e.target.value)}
                  className="form-textarea"
                  rows={4}
                />
              </div>

              <div className="form-group">
                <label>Priority Level</label>
                <select
                  value={newPriority}
                  onChange={(e) => setNewPriority(e.target.value as TaskPriority)}
                  className="form-input"
                >
                  <option value="LOW">LOW</option>
                  <option value="MEDIUM">MEDIUM</option>
                  <option value="HIGH">HIGH</option>
                  <option value="CRITICAL">CRITICAL</option>
                </select>
              </div>

              <div className="modal-footer">
                <button
                  type="button"
                  className="btn-secondary"
                  onClick={() => setIsCreateModalOpen(false)}
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="btn-primary"
                  disabled={isSubmitting || !newTitle.trim()}
                >
                  {isSubmitting ? 'Creating...' : 'Create Task'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
