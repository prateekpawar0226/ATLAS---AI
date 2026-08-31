export interface HealthStatus {
  status: string;
  timestamp: string;
  version: string;
  environment: string;
  service?: string;
  database?: {
    status?: string;
    message?: string;
    latency_ms?: number | null;
  };
  services?: {
    database: {
      status: string;
      latency_ms: number | null;
      type: string;
      error: string | null;
    };
    ai_gateway?: {
      status: string;
      provider: string;
      model: string;
    };
  };
}

export interface HealthCheckState {
  data: HealthStatus | null;
  isLoading: boolean;
  error: string | null;
  lastChecked: Date | null;
  clientLatencyMs: number | null;
}

export interface Employee {
  id: string;
  name: string;
  role: string;
  responsibilities: string;
  system_instructions: string;
  status: 'active' | 'archived';
  created_at: string;
  updated_at: string;
}

export interface EmployeeCreate {
  name: string;
  role: string;
  responsibilities: string;
  system_instructions: string;
}

export type EmployeeCreateInput = EmployeeCreate;

export interface EmployeeUpdate {
  name?: string;
  role?: string;
  responsibilities?: string;
  system_instructions?: string;
  status?: 'active' | 'archived';
}

export interface SourceAttribution {
  document_id: string;
  filename: string;
  page_number: number | null;
  chunk_id: string;
  similarity: number;
}

export interface ToolExecutionResponse {
  id?: string;
  tool_name: string;
  status: 'success' | 'error' | 'permission_denied';
  input_metadata: Record<string, any>;
  output_metadata: Record<string, any>;
  error_message?: string | null;
  duration_ms: number;
}

export interface Message {
  id: string;
  conversation_id: string;
  role: 'user' | 'assistant';
  content: string;
  created_at: string;
  sources?: SourceAttribution[];
  tool_executions?: ToolExecutionResponse[];
}

export interface Conversation {
  id: string;
  employee_id: string;
  created_at: string;
  updated_at: string;
  employee?: Employee;
  messages?: Message[];
}

export interface SendMessageResponse {
  user_message: Message;
  assistant_message: Message;
  sources: SourceAttribution[];
  tool_executions: ToolExecutionResponse[];
}

export interface Document {
  id: string;
  employee_id: string;
  filename: string;
  original_filename: string;
  mime_type: string;
  file_size: number;
  checksum: string;
  status: 'uploaded' | 'processing' | 'ready' | 'failed';
  processing_error: string | null;
  chunk_count: number;
  created_at: string;
  updated_at: string;
}

export interface KnowledgeSearchResult {
  chunk_id: string;
  document_id: string;
  filename: string;
  content: string;
  page_number: number | null;
  similarity: number;
}

export interface KnowledgeSearchResponse {
  query: string;
  results: KnowledgeSearchResult[];
  total_results: number;
}

export interface ToolDefinition {
  name: string;
  description: string;
  permission: 'READ_ONLY' | 'COMPUTATION' | 'ACTION';
  risk_level: 'LOW' | 'MEDIUM' | 'HIGH';
  parameters_schema: Record<string, any>;
  enabled: boolean;
}

export interface ToolListResponse {
  tools: ToolDefinition[];
  total_tools: number;
}

// Phase 5 Evaluation & Observability Types
export interface EvaluationCase {
  id: string;
  category: string;
  difficulty: 'easy' | 'medium' | 'hard';
  question: string;
  expected_answer_facts: string[];
  expected_sources: string[];
  expected_tools: string[];
  employee_id?: string | null;
  active: boolean;
  created_at: string;
  updated_at: string;
}

export interface EvaluationCaseListResponse {
  cases: EvaluationCase[];
  total_cases: number;
}

export interface EvaluationCaseResult {
  id: string;
  run_id: string;
  case_id?: string | null;
  question: string;
  actual_answer: string;
  expected_facts: string[];
  retrieved_sources: string[];
  actual_tools: string[];
  metrics: {
    hit_at_k?: number;
    source_recall?: number;
    retrieval_precision?: number;
    mrr?: number;
    fact_coverage?: number;
    groundedness?: number;
    answer_relevance?: number;
    tool_selection_accuracy?: number;
    tool_success_rate?: number;
    unsupported_claims_count?: number;
  };
  passed: boolean;
  latency_ms: number;
  error_message?: string | null;
  created_at: string;
}

export interface EvaluationRun {
  id: string;
  dataset_name: string;
  total_cases: number;
  passed_cases: number;
  failed_cases: number;
  status: 'running' | 'completed' | 'failed';
  metrics: {
    hit_at_k?: number;
    source_recall?: number;
    retrieval_precision?: number;
    mrr?: number;
    fact_coverage?: number;
    groundedness?: number;
    answer_relevance?: number;
    tool_selection_accuracy?: number;
    tool_success_rate?: number;
    avg_latency_ms?: number;
    total_evaluated_cases?: number;
  };
  started_at: string;
  completed_at?: string | null;
}

export interface EvaluationRunListResponse {
  runs: EvaluationRun[];
  total_runs: number;
}

export interface EvaluationCaseResultListResponse {
  results: EvaluationCaseResult[];
  total_results: number;
}

export interface EvaluationMetricsSummary {
  has_run: boolean;
  run_id?: string;
  completed_at?: string;
  passed_cases?: number;
  failed_cases?: number;
  hit_at_k: number;
  source_recall: number;
  retrieval_precision: number;
  mrr: number;
  fact_coverage: number;
  groundedness: number;
  answer_relevance: number;
  tool_selection_accuracy: number;
  tool_success_rate: number;
  avg_latency_ms: number;
}

export interface LatencyPercentiles {
  count: number;
  avg_ms: number;
  min_ms: number;
  max_ms: number;
  p50_ms: number;
  p95_ms: number;
  sample_size_label: string;
}

export interface ObservabilitySummary {
  total_requests: number;
  successful_requests: number;
  failed_requests: number;
  error_rate: number;
  p50_latency_ms: number;
  p95_latency_ms: number;
  avg_latency_ms: number;
  sample_size_label: string;
}

export interface LatencyMetrics {
  overall: LatencyPercentiles;
  retrieval: LatencyPercentiles;
  model: LatencyPercentiles;
  tool: LatencyPercentiles;
}

export interface ErrorMetrics {
  total_errors: number;
  categories: Record<string, number>;
}

export interface ToolBreakdownItem {
  count: number;
  success: number;
  failed: number;
  total_ms: number;
  avg_duration_ms: number;
  success_rate: number;
}

export interface ToolObservability {
  total_tool_executions: number;
  tool_success_rate: number;
  avg_tool_latency_ms: number;
  tools_breakdown: Record<string, ToolBreakdownItem>;
}

export interface RetrievalObservability {
  total_retrieval_queries: number;
  retrieval_latency: LatencyPercentiles;
}

// Phase 6 Memory Subsystem Types
export type MemoryType = 'USER_PREFERENCE' | 'TASK_CONTEXT' | 'EXPLICIT_MEMORY';
export type MemoryStatus = 'ACTIVE' | 'ARCHIVED' | 'DELETED';

export interface MemoryItem {
  id: string;
  employee_id: string;
  user_scope_id?: string | null;
  memory_type: MemoryType;
  content: string;
  source: string;
  importance: number;
  confidence: number;
  status: MemoryStatus;
  created_at: string;
  updated_at: string;
  last_accessed_at?: string | null;
  expires_at?: string | null;
}

export interface MemoryCreateInput {
  content: string;
  memory_type?: MemoryType;
  importance?: number;
  confidence?: number;
  user_scope_id?: string | null;
  expires_at?: string | null;
}

export interface MemoryUpdateInput {
  content?: string;
  importance?: number;
  memory_type?: MemoryType;
  status?: MemoryStatus;
  expires_at?: string | null;
}

export interface MemoryListResponse {
  memories: MemoryItem[];
  total_memories: number;
}

export interface MemorySearchResponse {
  query: string;
  results: MemoryItem[];
  total_results: number;
}

export interface MemoryCleanupResponse {
  archived_count: number;
  message: string;
}

// Phase 7 Task Planning & Workflow Types
export type TaskStatus = 'PENDING' | 'PLANNING' | 'READY' | 'RUNNING' | 'WAITING_APPROVAL' | 'PAUSED' | 'COMPLETED' | 'FAILED' | 'CANCELLED';
export type TaskPriority = 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
export type StepType = 'KNOWLEDGE_RETRIEVAL' | 'MEMORY_RETRIEVAL' | 'LLM_PROCESSING' | 'TOOL_EXECUTION' | 'HUMAN_APPROVAL' | 'VERIFICATION';
export type StepStatus = 'PENDING' | 'READY' | 'RUNNING' | 'WAITING_APPROVAL' | 'COMPLETED' | 'FAILED' | 'SKIPPED' | 'CANCELLED';
export type ApprovalDecision = 'PENDING' | 'APPROVED' | 'REJECTED' | 'EXPIRED' | 'CANCELLED';

export interface TaskItem {
  id: string;
  employee_id: string;
  conversation_id?: string | null;
  title: string;
  description?: string | null;
  status: TaskStatus;
  priority: TaskPriority;
  total_steps: number;
  completed_steps: number;
  error_category?: string | null;
  error_message_safe?: string | null;
  created_at: string;
  updated_at: string;
  started_at?: string | null;
  completed_at?: string | null;
  cancelled_at?: string | null;
}

export interface TaskListResponse {
  tasks: TaskItem[];
  total: number;
}

export interface TaskStepItem {
  id: string;
  task_id: string;
  sequence: number;
  title: string;
  description?: string | null;
  step_type: StepType;
  status: StepStatus;
  tool_name?: string | null;
  requires_approval: boolean;
  risk_level: string;
  retry_count: number;
  max_retries: number;
  input_reference?: Record<string, any> | null;
  output_reference?: Record<string, any> | null;
  error_category?: string | null;
  error_message_safe?: string | null;
  started_at?: string | null;
  completed_at?: string | null;
  created_at: string;
  updated_at: string;
}

export interface TaskStepListResponse {
  steps: TaskStepItem[];
  total: number;
}

export interface ApprovalItem {
  id: string;
  task_id: string;
  step_id: string;
  requested_at: string;
  requested_by?: string | null;
  decision: ApprovalDecision;
  decided_at?: string | null;
  decision_reason?: string | null;
  expires_at?: string | null;
  action_summary?: string | null;
  risk_level?: string | null;
  tool_name?: string | null;
}

export interface ApprovalListResponse {
  approvals: ApprovalItem[];
  total: number;
}

export interface TaskProgressResponse {
  task_id: string;
  status: TaskStatus;
  total_steps: number;
  completed_steps: number;
  progress_percent: number;
  current_step_sequence?: number | null;
  current_step_title?: string | null;
}

export interface TaskCreateInput {
  employee_id: string;
  title: string;
  description?: string;
  priority?: TaskPriority;
  conversation_id?: string;
}

export interface TaskPlanResponse {
  task_id: string;
  plan_title: string;
  plan_description: string;
  steps: { sequence: number; title: string; description: string; step_type: string; tool_name?: string | null; requires_approval: boolean; risk_level: string; }[];
  validation_valid: boolean;
  validation_errors: string[];
  validation_warnings: string[];
}

// Phase 8 Guardrails, Safety & Reliability Types
export type GuardrailDecisionType = 'ALLOW' | 'BLOCK' | 'WARN' | 'REVIEW';
export type ReviewStatusType = 'PENDING' | 'APPROVED' | 'REJECTED' | 'EXPIRED' | 'CANCELLED';

export interface GuardrailEventItem {
  id: string;
  event_type: string;
  decision: GuardrailDecisionType;
  category: string;
  rule_id?: string | null;
  confidence: number;
  reason_safe?: string | null;
  employee_id: string;
  conversation_id?: string | null;
  task_id?: string | null;
  sanitized_payload?: Record<string, any> | null;
  created_at: string;
}

export interface GuardrailEventListResponse {
  events: GuardrailEventItem[];
  total: number;
}

export interface GuardrailMetricsSummary {
  total_evaluations: number;
  blocked_count: number;
  warning_count: number;
  review_count: number;
  block_rate: number;
  warning_rate: number;
  prompt_injections_detected: number;
  secret_leakages_sanitized: number;
  total_review_requests: number;
  pending_reviews: number;
  resolved_reviews: number;
}

export interface ReviewRequestItem {
  id: string;
  employee_id: string;
  conversation_id?: string | null;
  task_id?: string | null;
  step_id?: string | null;
  category: string;
  severity: string;
  summary: string;
  safe_context?: Record<string, any> | null;
  status: ReviewStatusType;
  decision_reason?: string | null;
  expires_at?: string | null;
  resolved_at?: string | null;
  resolved_by?: string | null;
  created_at: string;
}

export interface ReviewRequestListResponse {
  reviews: ReviewRequestItem[];
  total: number;
}

export interface ReliabilitySignals {
  response_length: number;
  citation_presence: boolean;
  citation_validity: number;
  retrieved_context_utilization: number;
  tool_use_validity: number;
  structured_output_validity: number;
  guardrail_decision: string;
  reliability_score: number;
  quality_label: string;
}

// ──────────────────────────────────────────────────────────
// Phase 9: Identity, Organizations & Multi-Tenancy Types
// ──────────────────────────────────────────────────────────

export type MemberRole = 'OWNER' | 'ADMIN' | 'MEMBER' | 'VIEWER';

export interface OrganizationMembershipSummary {
  membership_id: string;
  organization_id: string;
  organization_name: string;
  organization_slug: string;
  role: MemberRole;
  status: string;
}

export interface UserProfile {
  id: string;
  email: string;
  display_name: string;
  status: string;
  created_at: string;
  last_login_at?: string | null;
  organizations: OrganizationMembershipSummary[];
}

export interface AuthTokens {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in: number;
  user_id: string;
  organization_id?: string | null;
  role?: MemberRole | null;
  requires_2fa?: boolean;
  two_factor_token?: string | null;
  message?: string | null;
}

export interface OrganizationItem {
  id: string;
  name: string;
  slug: string;
  status: string;
  created_at: string;
  updated_at: string;
  role?: MemberRole | null;
}

export interface OrganizationListResponse {
  items: OrganizationItem[];
  total: number;
}

export interface MemberItem {
  id: string;
  organization_id: string;
  user_id: string;
  email: string;
  display_name: string;
  role: MemberRole;
  status: string;
  created_at: string;
}

export interface MemberListResponse {
  items: MemberItem[];
  total: number;
}

// ──────────────────────────────────────────────────────────
// Phase 10: Enterprise Integrations & Connectors
// ──────────────────────────────────────────────────────────

export interface ConnectorCatalogItem {
  connector_type: string;
  display_name: string;
  capabilities: string[];
}

export interface ConnectorCatalogResponse {
  items: ConnectorCatalogItem[];
  total: number;
}

export interface ConnectorConnection {
  id: string;
  organization_id: string;
  connector_type: string;
  display_name: string;
  status: 'CONNECTED' | 'DISCONNECTED' | 'ERROR' | 'REVOKED' | 'PENDING';
  external_account_id?: string | null;
  scopes: string[];
  last_health_check_at?: string | null;
  health_details?: {
    status?: string;
    is_healthy?: boolean;
    latency_ms?: number;
    message?: string;
  };
  created_at: string;
  updated_at: string;
}

export interface ConnectorConnectionListResponse {
  items: ConnectorConnection[];
  total: number;
}

export interface ConnectorConnectionCreatePayload {
  connector_type: string;
  display_name: string;
  credentials?: Record<string, any>;
  external_account_id?: string;
  scopes?: string[];
}

export interface ConnectorConnectionUpdatePayload {
  display_name?: string;
  status?: string;
  credentials?: Record<string, any>;
  scopes?: string[];
}

export interface EmployeeConnectorPermission {
  id: string;
  organization_id: string;
  employee_id: string;
  connector_connection_id: string;
  capability: string;
  enabled: boolean;
  created_at: string;
  updated_at: string;
}

export interface EmployeeConnectorPermissionListResponse {
  items: EmployeeConnectorPermission[];
  total: number;
}

export interface EmployeeConnectorPermissionCreatePayload {
  connector_connection_id: string;
  capability: string;
  enabled?: boolean;
}

export interface ConnectorAuditEvent {
  id: string;
  organization_id: string;
  user_id?: string | null;
  employee_id?: string | null;
  connector_connection_id: string;
  connector_type: string;
  capability: string;
  action: string;
  status: string;
  latency_ms?: number | null;
  provider_request_id?: string | null;
  sanitized_details?: Record<string, any>;
  created_at: string;
}

export interface ConnectorAuditListResponse {
  items: ConnectorAuditEvent[];
  total: number;
}

export interface OAuthStartResponse {
  auth_url: string;
  state_token: string;
  connector_type: string;
}

// ==========================================
// Phase 11: Analytics & Organizational Intelligence
// ==========================================

export interface ExecutiveOverviewData {
  time_window: string;
  start_date: string;
  end_date: string;
  total_ai_employees: number;
  active_ai_employees: number;
  archived_ai_employees: number;
  total_tasks: number;
  completed_tasks: number;
  failed_tasks: number;
  running_tasks: number;
  task_backlog: number;
  task_completion_rate: number;
  automation_rate: number;
  operational_reliability_score: number;
  total_conversations: number;
  total_messages: number;
  total_tool_executions: number;
  total_connector_executions: number;
  total_guardrail_events: number;
  pending_reviews: number;
  active_insights_count: number;
}

export interface TaskAnalyticsData {
  time_window: string;
  start_date: string;
  end_date: string;
  total_tasks: number;
  completed_tasks: number;
  failed_tasks: number;
  cancelled_tasks: number;
  running_tasks: number;
  pending_tasks: number;
  waiting_approval_tasks: number;
  completion_rate: number;
  failure_rate: number;
  cancellation_rate: number;
  approval_rate: number;
  retry_rate: number;
  recovery_rate: number;
  backlog: number;
  throughput_per_day: number;
  avg_completion_time_seconds?: number | null;
  median_completion_time_seconds?: number | null;
  p95_completion_time_seconds?: number | null;
}

export interface EmployeePerformanceItem {
  employee_id: string;
  name: string;
  role: string;
  status: string;
  total_tasks: number;
  completed_tasks: number;
  failed_tasks: number;
  completion_rate: number;
  failure_rate: number;
  avg_duration_seconds?: number | null;
  tool_executions: number;
  tool_success_rate: number;
  guardrail_events: number;
  message_count: number;
  effectiveness_score: number;
}

export interface EmployeeAnalyticsData {
  time_window: string;
  start_date: string;
  end_date: string;
  employees: EmployeePerformanceItem[];
  total_count: number;
}

export interface WorkflowAnalyticsData {
  time_window: string;
  start_date: string;
  end_date: string;
  total_steps: number;
  completed_steps: number;
  failed_steps: number;
  step_success_rate: number;
  step_retry_rate: number;
  avg_step_duration_seconds?: number | null;
  median_step_duration_seconds?: number | null;
  p95_step_duration_seconds?: number | null;
  frequently_failing_steps: Record<string, { failed: number; total: number }>;
}

export interface ToolAnalyticsData {
  time_window: string;
  start_date: string;
  end_date: string;
  total_invocations: number;
  successful_calls: number;
  failed_calls: number;
  denied_calls: number;
  success_rate: number;
  avg_latency_ms?: number | null;
  median_latency_ms?: number | null;
  p95_latency_ms?: number | null;
  by_tool: Record<string, {
    total: number;
    success: number;
    error: number;
    denied: number;
    success_rate: number;
    avg_latency_ms?: number | null;
  }>;
}

export interface ConnectorAnalyticsData {
  time_window: string;
  start_date: string;
  end_date: string;
  total_operations: number;
  successful_operations: number;
  failures: number;
  rate_limit_events: number;
  timeout_events: number;
  auth_failures: number;
  success_rate: number;
  avg_latency_ms?: number | null;
  median_latency_ms?: number | null;
  p95_latency_ms?: number | null;
  active_connections: number;
  by_type: Record<string, {
    total: number;
    success: number;
    error: number;
    rate_limit: number;
    timeout: number;
    auth_failure: number;
    success_rate: number;
    avg_latency_ms?: number | null;
  }>;
  by_capability: Record<string, number>;
}

export interface SafetyAnalyticsData {
  time_window: string;
  start_date: string;
  end_date: string;
  total_events: number;
  blocks: number;
  redactions: number;
  reviews_flagged: number;
  prompt_injections: number;
  secret_leaks: number;
  grounding_failures: number;
  tool_blocks: number;
  memory_violations: number;
  workflow_violations: number;
  guardrail_block_rate: number;
  by_category: Record<string, number>;
  by_stage: Record<string, number>;
}

export interface MemoryAnalyticsData {
  time_window: string;
  start_date: string;
  end_date: string;
  created: number;
  updated: number;
  deleted: number;
  expired: number;
  retrieved: number;
  total_active_memories: number;
}

export interface ReviewAnalyticsData {
  time_window: string;
  start_date: string;
  end_date: string;
  total_reviews: number;
  approved: number;
  rejected: number;
  pending: number;
  expired: number;
  approval_rate: number;
  rejection_rate: number;
  review_backlog: number;
  avg_review_duration_seconds?: number | null;
}

export interface ReliabilityAnalyticsData {
  time_window: string;
  start_date: string;
  end_date: string;
  operational_reliability_score: number;
  ai_reliability_rate: number;
  workflow_reliability_rate: number;
  tool_reliability_rate: number;
  connector_reliability_rate: number;
  safety_reliability_rate: number;
  avg_ai_latency_ms?: number | null;
  median_ai_latency_ms?: number | null;
  p95_ai_latency_ms?: number | null;
  ai_error_categories: Record<string, number>;
}

export interface UsageAnalyticsData {
  time_window: string;
  start_date: string;
  end_date: string;
  total_interactions: number;
  estimated_input_tokens: number;
  estimated_output_tokens: number;
  estimated_total_tokens: number;
  total_tool_executions: number;
  total_connector_operations: number;
  estimation_notice: string;
}

export interface TrendItem {
  current: number;
  previous: number;
  absolute_change: number;
  percentage_change: number;
}

export interface TrendsAnalyticsData {
  current_window: string;
  start_date: string;
  end_date: string;
  previous_start_date: string;
  previous_end_date: string;
  trends: Record<string, TrendItem>;
}

export interface InsightItem {
  id: string;
  type: string;
  severity: 'INFO' | 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  title: string;
  description: string;
  evidence: Record<string, any>;
  status: 'ACTIVE' | 'ACKNOWLEDGED' | 'DISMISSED';
  affected_entity_type?: string | null;
  affected_entity_id?: string | null;
  created_at: string;
  updated_at: string;
}

export interface InsightListResponse {
  items: InsightItem[];
  total: number;
}

// ==========================================
// Phase 12: SaaS Control Plane & Usage Governance
// ==========================================

export interface PlanCatalogItem {
  id: string;
  code: string;
  name: string;
  description?: string | null;
  status: string;
  version: number;
  entitlements: Record<string, any>;
  quotas: Record<string, any>;
  created_at: string;
}

export interface PlanCatalogResponse {
  plans: PlanCatalogItem[];
  total: number;
}

export interface OrganizationPlanAssignmentData {
  id: string;
  organization_id: string;
  plan_id: string;
  plan_code: string;
  plan_name: string;
  plan_version: number;
  status: 'TRIAL' | 'ACTIVE' | 'SUSPENDED' | 'GRACE' | 'CANCELLED';
  trial_starts_at?: string | null;
  trial_ends_at?: string | null;
  grace_ends_at?: string | null;
  custom_quota_overrides?: Record<string, any> | null;
  custom_entitlement_overrides?: Record<string, any> | null;
  assigned_at: string;
  updated_at: string;
}

export interface EntitlementsResponse {
  organization_id: string;
  plan_code: string;
  entitlements: Record<string, any>;
}

export interface QuotaMeterItem {
  metric: string;
  limit: number;
  used: number;
  remaining: number;
  percentage_used: number;
  state: 'AVAILABLE' | 'WARNING' | 'EXHAUSTED' | 'BLOCKED';
  period: 'LIFETIME' | 'DAILY' | 'WEEKLY' | 'MONTHLY';
  period_bucket: string;
  start_date: string;
  end_date: string;
  enforcement: 'BLOCK' | 'WARN' | 'ALLOW';
}

export interface QuotaSummaryResponse {
  organization_id: string;
  plan_code: string;
  plan_status: string;
  quota_meters: QuotaMeterItem[];
}

export interface UsageSummaryResponse {
  organization_id: string;
  plan_code: string;
  plan_status: string;
  quota_meters: QuotaMeterItem[];
}

export interface MetricUsageDataPoint {
  id: string;
  metric: string;
  quantity: number;
  source: string;
  reference_id?: string | null;
  period_bucket: string;
  occurred_at: string;
}

export interface MetricUsageHistoryResponse {
  organization_id: string;
  metric: string;
  total_quantity: number;
  records: MetricUsageDataPoint[];
}

export interface SaaSAuditEventItem {
  id: string;
  organization_id: string;
  user_id?: string | null;
  event_type: string;
  action: string;
  details: Record<string, any>;
  created_at: string;
}

export interface SaaSAuditEventListResponse {
  items: SaaSAuditEventItem[];
  total: number;
}

// Phase 14 Security & Privacy Types
export interface SecurityPostureSummary {
  title: string;
  posture_score: number;
  max_score: number;
  controls_summary: {
    total: number;
    implemented: number;
    partially_implemented: number;
    not_implemented: number;
    external_process_required: number;
    implementation_rate_percent: number;
  };
  findings_summary: {
    critical: number;
    high: number;
    medium: number;
    total_open_findings: number;
  };
  active_incidents_count: number;
  category_breakdown: Record<string, {
    total: number;
    implemented: number;
    coverage_percent: number;
  }>;
  notice: string;
}

export interface SecurityControlItem {
  id: string;
  control_id: string;
  category: string;
  title: string;
  description: string;
  implementation_status: 'IMPLEMENTED' | 'PARTIALLY_IMPLEMENTED' | 'NOT_IMPLEMENTED' | 'EXTERNAL_PROCESS_REQUIRED';
  evidence_reference?: string | null;
  last_verified_at?: string | null;
  owner_role: string;
  severity_if_missing: 'CRITICAL' | 'HIGH' | 'MEDIUM' | 'LOW';
}

export interface SecurityIncidentItem {
  id: string;
  organization_id?: string | null;
  category: string;
  severity: 'CRITICAL' | 'HIGH' | 'MEDIUM' | 'LOW';
  status: 'DETECTED' | 'TRIAGED' | 'CONTAINED' | 'RECOVERED' | 'CLOSED';
  summary: string;
  details?: Record<string, any>;
  evidence_reference?: string | null;
  detected_at: string;
  resolved_at?: string | null;
}

export interface SecurityReviewItem {
  id: string;
  title: string;
  severity: string;
  status: 'OPEN' | 'IN_REVIEW' | 'MITIGATED' | 'ACCEPTED_RISK' | 'CLOSED';
  affected_component: string;
  control_id?: string | null;
  mitigation_plan?: string | null;
  created_at: string;
}

export interface PrivacySettingsItem {
  id: string;
  organization_id: string;
  conversation_retention_days: number;
  memory_retention_days: number;
  audit_retention_days: number;
  analytics_participation: boolean;
  data_processing_status: string;
  connector_data_handling: string;
  updated_at?: string | null;
}

export interface DataExportRecordItem {
  id: string;
  filename: string;
  status: string;
  size_bytes: number;
  sha256?: string | null;
  expires_at?: string | null;
  created_at: string;
}

export interface DataDeletionRequestItem {
  id: string;
  scope: string;
  status: string;
  scheduled_for: string;
  completed_at?: string | null;
  created_at: string;
}

export interface EmployeeTemplate {
  id: string;
  key: string;
  name: string;
  role: string;
  badge: string;
  category: string;
  description: string;
  responsibilities: string;
  system_instructions: string;
  suggested_tools: string[];
  suggested_connectors: string[];
  starter_prompts: string[];
}

export interface OnboardingProgressState {
  id: string;
  user_id: string;
  organization_id: string;
  current_step: number;
  completed_steps: number[];
  selected_use_case?: string | null;
  is_completed: boolean;
  progress_data?: Record<string, any>;
  created_at?: string | null;
  updated_at?: string | null;
  completed_at?: string | null;
}

export interface SearchResultItem {
  type: 'EMPLOYEE' | 'TASK' | 'DOCUMENT' | 'CONNECTOR' | 'INSIGHT';
  id: string;
  title: string;
  subtitle?: string;
  description?: string;
  url: string;
  status?: string;
}

export interface NotificationItem {
  id: string;
  organization_id: string;
  user_id?: string | null;
  notification_type: string;
  title: string;
  message: string;
  link?: string | null;
  is_read: boolean;
  metadata?: Record<string, any>;
  created_at?: string | null;
}

export interface UserPreferenceItem {
  id: string;
  user_id: string;
  theme: 'dark' | 'light' | 'system';
  reduced_motion: boolean;
  timezone: string;
  notifications_enabled: boolean;
  default_org_id?: string | null;
  default_employee_id?: string | null;
  tour_completed: boolean;
  updated_at?: string | null;
}

export interface SupportTicketItem {
  id: string;
  organization_id: string;
  user_id: string;
  category: string;
  subject: string;
  message: string;
  priority: 'LOW' | 'MEDIUM' | 'HIGH' | 'URGENT';
  status: 'OPEN' | 'IN_PROGRESS' | 'RESOLVED' | 'CLOSED';
  resolution_notes?: string | null;
  created_at: string;
  updated_at?: string | null;
}

export interface ProductFeedbackItem {
  id: string;
  organization_id: string;
  user_id: string;
  category: 'BUG' | 'FEATURE_REQUEST' | 'USABILITY' | 'OTHER';
  rating?: number | null;
  comment: string;
  page_url?: string | null;
  created_at: string;
}

export interface ProductMetricsItem {
  organization_id: string;
  activation_score: number;
  onboarding_completion_rate: number;
  total_employees: number;
  total_tasks: number;
  completed_tasks: number;
  total_documents: number;
  active_connectors: number;
  milestones_achieved: string[];
  features_activated: {
    ai_employees: boolean;
    company_knowledge: boolean;
    autonomous_tasks: boolean;
    enterprise_connectors: boolean;
  };
  privacy_guarantee: string;
}

export interface DemoWorkspaceBundle {
  organization: {
    id: string;
    name: string;
    slug: string;
    is_demo: boolean;
    plan: string;
  };
  employees: Array<{
    id: string;
    name: string;
    role: string;
    status: string;
    responsibilities: string;
    system_instructions: string;
    tools: string[];
  }>;
  documents: Array<{
    id: string;
    title: string;
    file_type: string;
    status: string;
    chunk_count: number;
    snippet: string;
  }>;
  tasks: Array<{
    id: string;
    title: string;
    status: string;
    steps_count: number;
    result_summary: string;
  }>;
  connectors: Array<{
    id: string;
    connector_type: string;
    display_name: string;
    status: string;
    health_status: string;
    capabilities: string[];
  }>;
  conversations: Array<{
    id: string;
    employee_id: string;
    title: string;
    messages: Array<{
      role: string;
      content: string;
      source_attribution?: string;
      grounded?: boolean;
    }>;
  }>;
  is_synthetic: boolean;
  notice: string;
}

// ──────────────────────────────────────────────────────────
// Phase 16: Beta Validation & Production Readiness Types
// ──────────────────────────────────────────────────────────

export type CheckStatus = 'PASS' | 'WARN' | 'FAIL' | 'NOT_RUN';
export type ReleaseSeverity = 'CRITICAL' | 'HIGH' | 'MEDIUM' | 'LOW';

export interface ReleaseCheckResult {
  check_id: string;
  name: string;
  category: string;
  severity: ReleaseSeverity;
  status: CheckStatus;
  score_weight: number;
  message: string;
  details?: Record<string, any>;
  executed_at: string;
}

export interface ReadinessSummary {
  overall_score: number;
  release_status: 'BETA READY' | 'BETA BLOCKED' | 'WARNINGS';
  is_beta_ready: boolean;
  critical_blockers_count: number;
  warnings_count: number;
  passed_checks_count: number;
  total_checks_count: number;
  checks: ReleaseCheckResult[];
  evaluated_at: string;
}

export interface CostUsageData {
  ai_requests: number;
  estimated_prompt_tokens: number;
  estimated_completion_tokens: number;
  total_estimated_tokens: number;
  connector_operations: number;
  task_executions: number;
  successful_workflows: number;
}

export interface CostEstimatesData {
  total_cost_usd: number;
  avg_cost_per_task_usd: number;
  avg_cost_per_successful_workflow_usd: number;
}

export interface CostSummaryResponse {
  organization_id: string;
  is_estimate: boolean;
  currency: string;
  usage: CostUsageData;
  estimated_costs: CostEstimatesData;
}

// ==========================================
// Admin & Interactive Test Studio Types
// ==========================================

export interface AdminDatasetStats {
  organizations: number;
  users: number;
  employees: number;
  documents: number;
  document_chunks: number;
  tasks: number;
  task_steps: number;
  conversations: number;
  messages: number;
  memories: number;
  connectors: number;
  connector_permissions: number;
  connector_audit_logs: number;
  guardrail_events: number;
  tool_executions: number;
  timestamp: string;
}

export interface AdminSeedResponse {
  message: string;
  dataset_type: string;
  created_counts: Record<string, number>;
  primary_org_id?: string;
  primary_org_slug?: string;
  timestamp: string;
}

export interface AdminConnectorTestPayload {
  connector_type: string;
  action: string;
  payload: Record<string, any>;
  simulate_condition?: string;
}

export interface AdminConnectorTestResponse {
  status: 'PASS' | 'FAIL' | 'EXPECTED_ERROR';
  http_status: number;
  connector_type: string;
  action: string;
  latency_ms: number;
  response?: any;
  error_class?: string;
  error_message?: string;
  audit_recorded: boolean;
  timestamp: string;
}

export interface SystemTestStep {
  step: string;
  status: 'PASS' | 'FAIL' | 'WARN';
  details?: string;
}

export interface SystemTestResult {
  test_id: string;
  name: string;
  status: 'PASS' | 'FAIL' | 'WARN';
  latency_ms: number;
  steps: SystemTestStep[];
  details?: string;
  error?: string;
}

export interface AllSystemTestsResponse {
  total_tests: number;
  passed_tests: number;
  failed_tests: number;
  score_percentage: number;
  overall_status: 'PASS' | 'FAIL';
  total_duration_ms: number;
  test_results: SystemTestResult[];
  timestamp: string;
}

export interface FreePlatformItem {
  name: string;
  tier: string;
  config_file: string;
  setup_time_mins: number;
  guide: string;
}

export interface ZeroCostAIModeItem {
  provider: string;
  cost: string;
  env_config: string;
}

export interface AdminDeploymentConfigResponse {
  supported_free_platforms: FreePlatformItem[];
  zero_cost_ai_modes: ZeroCostAIModeItem[];
  recommended_production_env: Record<string, string>;
}
