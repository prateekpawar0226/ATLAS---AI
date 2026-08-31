import {
  HealthStatus,
  Employee,
  EmployeeCreate,
  EmployeeUpdate,
  Conversation,
  Message,
  SendMessageResponse,
  Document,
  KnowledgeSearchResponse,
  ToolListResponse,
  ToolDefinition,
  EvaluationRun,
  EvaluationRunListResponse,
  EvaluationCaseResultListResponse,
  EvaluationMetricsSummary,
  EvaluationCaseListResponse,
  ObservabilitySummary,
  LatencyMetrics,
  ErrorMetrics,
  ToolObservability,
  RetrievalObservability,
  MemoryItem,
  MemoryCreateInput,
  MemoryUpdateInput,
  MemoryListResponse,
  MemorySearchResponse,
  MemoryCleanupResponse,
  TaskItem,
  TaskListResponse,
  TaskStepListResponse,
  ApprovalListResponse,
  TaskProgressResponse,
  TaskCreateInput,
  TaskPlanResponse,
  GuardrailEventListResponse,
  GuardrailMetricsSummary,
  ReviewRequestItem,
  ReviewRequestListResponse,
  AuthTokens,
  UserProfile,
  OrganizationItem,
  OrganizationListResponse,
  MemberListResponse,
  MemberItem,
  MemberRole,
  ConnectorCatalogItem,
  ConnectorCatalogResponse,
  ConnectorConnection,
  ConnectorConnectionListResponse,
  ConnectorConnectionCreatePayload,
  ConnectorConnectionUpdatePayload,
  EmployeeConnectorPermission,
  EmployeeConnectorPermissionListResponse,
  EmployeeConnectorPermissionCreatePayload,
  ConnectorAuditListResponse,
  OAuthStartResponse,
  ExecutiveOverviewData,
  TaskAnalyticsData,
  EmployeeAnalyticsData,
  WorkflowAnalyticsData,
  ToolAnalyticsData,
  ConnectorAnalyticsData,
  SafetyAnalyticsData,
  MemoryAnalyticsData,
  ReviewAnalyticsData,
  ReliabilityAnalyticsData,
  UsageAnalyticsData,
  TrendsAnalyticsData,
  InsightItem,
  InsightListResponse,
  PlanCatalogResponse,
  OrganizationPlanAssignmentData,
  EntitlementsResponse,
  QuotaSummaryResponse,
  UsageSummaryResponse,
  MetricUsageHistoryResponse,
  SaaSAuditEventListResponse,
  AdminDatasetStats,
  AdminSeedResponse,
  AdminConnectorTestPayload,
  AdminConnectorTestResponse,
  SystemTestResult,
  AllSystemTestsResponse,
  AdminDeploymentConfigResponse,
} from '../types';

const normalizeApiBase = (url?: string): string => {
  if (url && url.trim()) {
    const trimmed = url.trim().replace(/\/+$/, '');
    if (trimmed.startsWith('http://') || trimmed.startsWith('https://') || trimmed.startsWith('/')) {
      return trimmed;
    }
    return `https://${trimmed}`;
  }
  if (typeof window !== 'undefined' && window.location) {
    const hostname = window.location.hostname;
    const port = window.location.port;
    if (hostname === 'localhost' || hostname === '127.0.0.1') {
      if (port === '5173' || port === '3000') {
        return `http://${hostname}:8000`;
      }
      return window.location.origin;
    }
    return window.location.origin;
  }
  return import.meta.env.PROD ? 'https://atlas-ai-vie1.onrender.com' : 'http://localhost:8000';
};

const API_BASE = normalizeApiBase(import.meta.env.VITE_API_URL);

let authToken: string | null = localStorage.getItem('atlas_access_token');
let activeOrgId: string | null = localStorage.getItem('atlas_active_org_id');

export function setAuthSession(token: string | null, orgId?: string | null) {
  authToken = token;
  if (token) {
    localStorage.setItem('atlas_access_token', token);
  } else {
    localStorage.removeItem('atlas_access_token');
  }
  if (orgId !== undefined) {
    activeOrgId = orgId;
    if (orgId) {
      localStorage.setItem('atlas_active_org_id', orgId);
    } else {
      localStorage.removeItem('atlas_active_org_id');
    }
  }
}

export function getAuthToken(): string | null {
  return authToken;
}

export function getActiveOrgId(): string | null {
  return activeOrgId;
}

function getAuthHeaders(extraHeaders: Record<string, string> = {}): Record<string, string> {
  const headers: Record<string, string> = {
    ...extraHeaders,
  };
  if (authToken) {
    headers['Authorization'] = `Bearer ${authToken}`;
  }
  if (activeOrgId) {
    headers['X-Organization-Id'] = activeOrgId;
  }
  return headers;
}

async function handleResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    let errorDetail = `HTTP Error ${response.status}: ${response.statusText}`;
    try {
      const errorJson = await response.json();
      if (errorJson.detail) {
        errorDetail = typeof errorJson.detail === 'string'
          ? errorJson.detail
          : JSON.stringify(errorJson.detail);
      }
    } catch {
      // Non-JSON response
    }
    throw new Error(errorDetail);
  }
  return response.json() as Promise<T>;
}

export const apiService = {
  // ──────────────────────────────────────────────────────────
  // Authentication & User Identity (Phase 9)
  // ──────────────────────────────────────────────────────────
  async register(data: { email: string; password: string; display_name: string; organization_name?: string; organization_slug?: string }): Promise<AuthTokens> {
    const response = await fetch(`${API_BASE}/api/v1/auth/register`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    return handleResponse<AuthTokens>(response);
  },

  async guestLogin(): Promise<AuthTokens> {
    const response = await fetch(`${API_BASE}/api/v1/auth/guest`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
    });
    return handleResponse<AuthTokens>(response);
  },

  async login(data: { email: string; password: string; two_factor_code?: string; two_factor_token?: string }): Promise<AuthTokens> {
    const response = await fetch(`${API_BASE}/api/v1/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    return handleResponse<AuthTokens>(response);
  },

  async refreshSession(refreshToken: string): Promise<AuthTokens> {
    const response = await fetch(`${API_BASE}/api/v1/auth/refresh`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ refresh_token: refreshToken }),
    });
    return handleResponse<AuthTokens>(response);
  },

  async logout(refreshToken: string): Promise<{ message: string; revoked: boolean }> {
    const response = await fetch(`${API_BASE}/api/v1/auth/logout`, {
      method: 'POST',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify({ refresh_token: refreshToken }),
    });
    return handleResponse<{ message: string; revoked: boolean }>(response);
  },

  async getCurrentUser(): Promise<UserProfile> {
    const response = await fetch(`${API_BASE}/api/v1/auth/me`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<UserProfile>(response);
  },

  async updateUserProfile(data: { display_name: string }): Promise<UserProfile> {
    const response = await fetch(`${API_BASE}/api/v1/users/me`, {
      method: 'PATCH',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify(data),
    });
    return handleResponse<UserProfile>(response);
  },

  // ──────────────────────────────────────────────────────────
  // Organizations & Memberships (Phase 9)
  // ──────────────────────────────────────────────────────────
  async listOrganizations(): Promise<OrganizationListResponse> {
    const response = await fetch(`${API_BASE}/api/v1/organizations`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<OrganizationListResponse>(response);
  },

  async createOrganization(data: { name: string; slug?: string }): Promise<OrganizationItem> {
    const response = await fetch(`${API_BASE}/api/v1/organizations`, {
      method: 'POST',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify(data),
    });
    return handleResponse<OrganizationItem>(response);
  },

  async getOrganization(id: string): Promise<OrganizationItem> {
    const response = await fetch(`${API_BASE}/api/v1/organizations/${id}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<OrganizationItem>(response);
  },

  async updateOrganization(id: string, data: { name?: string; status?: string }): Promise<OrganizationItem> {
    const response = await fetch(`${API_BASE}/api/v1/organizations/${id}`, {
      method: 'PATCH',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify(data),
    });
    return handleResponse<OrganizationItem>(response);
  },

  async listOrganizationMembers(orgId: string): Promise<MemberListResponse> {
    const response = await fetch(`${API_BASE}/api/v1/organizations/${orgId}/members`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<MemberListResponse>(response);
  },

  async addOrganizationMember(orgId: string, data: { email: string; role: MemberRole }): Promise<MemberItem> {
    const response = await fetch(`${API_BASE}/api/v1/organizations/${orgId}/members`, {
      method: 'POST',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify(data),
    });
    return handleResponse<MemberItem>(response);
  },

  async updateMemberRole(orgId: string, userId: string, role: MemberRole): Promise<MemberItem> {
    const response = await fetch(`${API_BASE}/api/v1/organizations/${orgId}/members/${userId}`, {
      method: 'PATCH',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify({ role }),
    });
    return handleResponse<MemberItem>(response);
  },

  async removeOrganizationMember(orgId: string, userId: string): Promise<{ message: string; removed: boolean }> {
    const response = await fetch(`${API_BASE}/api/v1/organizations/${orgId}/members/${userId}`, {
      method: 'DELETE',
      headers: getAuthHeaders(),
    });
    return handleResponse<{ message: string; removed: boolean }>(response);
  },

  // ──────────────────────────────────────────────────────────
  // System Health
  // ──────────────────────────────────────────────────────────
  async getHealth(): Promise<HealthStatus> {
    const response = await fetch(`${API_BASE}/health`);
    return handleResponse<HealthStatus>(response);
  },

  async getHealthV1(): Promise<HealthStatus> {
    const response = await fetch(`${API_BASE}/api/v1/health`);
    return handleResponse<HealthStatus>(response);
  },

  // ──────────────────────────────────────────────────────────
  // Employee CRUD
  // ──────────────────────────────────────────────────────────
  async listEmployees(status?: 'active' | 'archived'): Promise<Employee[]> {
    const query = status ? `?status=${status}` : '';
    const response = await fetch(`${API_BASE}/api/v1/employees${query}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<Employee[]>(response);
  },

  async getEmployee(id: string): Promise<Employee> {
    const response = await fetch(`${API_BASE}/api/v1/employees/${id}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<Employee>(response);
  },

  async createEmployee(data: EmployeeCreate): Promise<Employee> {
    const response = await fetch(`${API_BASE}/api/v1/employees`, {
      method: 'POST',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify(data),
    });
    return handleResponse<Employee>(response);
  },

  async updateEmployee(id: string, data: EmployeeUpdate): Promise<Employee> {
    const response = await fetch(`${API_BASE}/api/v1/employees/${id}`, {
      method: 'PATCH',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify(data),
    });
    return handleResponse<Employee>(response);
  },

  async archiveEmployee(id: string): Promise<Employee> {
    const response = await fetch(`${API_BASE}/api/v1/employees/${id}`, {
      method: 'DELETE',
      headers: getAuthHeaders(),
    });
    return handleResponse<Employee>(response);
  },

  // ──────────────────────────────────────────────────────────
  // Conversations
  // ──────────────────────────────────────────────────────────
  async createConversation(employeeId: string): Promise<Conversation> {
    const response = await fetch(`${API_BASE}/api/v1/employees/${employeeId}/conversations`, {
      method: 'POST',
      headers: getAuthHeaders(),
    });
    return handleResponse<Conversation>(response);
  },

  async listConversations(employeeId: string): Promise<Conversation[]> {
    const response = await fetch(`${API_BASE}/api/v1/employees/${employeeId}/conversations`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<Conversation[]>(response);
  },

  async getConversationMessages(conversationId: string): Promise<Message[]> {
    const response = await fetch(`${API_BASE}/api/v1/conversations/${conversationId}/messages`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<Message[]>(response);
  },

  async sendMessage(conversationId: string, content: string): Promise<SendMessageResponse> {
    const response = await fetch(`${API_BASE}/api/v1/conversations/${conversationId}/messages`, {
      method: 'POST',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify({ content }),
    });
    return handleResponse<SendMessageResponse>(response);
  },

  // ──────────────────────────────────────────────────────────
  // Knowledge & Document Management (Phase 3 RAG)
  // ──────────────────────────────────────────────────────────
  async uploadDocument(employeeId: string, file: File): Promise<Document> {
    const formData = new FormData();
    formData.append('file', file);

    const response = await fetch(`${API_BASE}/api/v1/employees/${employeeId}/documents`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: formData,
    });
    return handleResponse<Document>(response);
  },

  async listDocuments(employeeId: string): Promise<Document[]> {
    const response = await fetch(`${API_BASE}/api/v1/employees/${employeeId}/documents`, {
      headers: getAuthHeaders(),
    });
    const result = await handleResponse<{ documents: Document[]; total: number }>(response);
    return result.documents || [];
  },

  async getDocument(employeeId: string, documentId: string): Promise<Document> {
    const response = await fetch(`${API_BASE}/api/v1/employees/${employeeId}/documents/${documentId}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<Document>(response);
  },

  async deleteDocument(employeeId: string, documentId: string): Promise<Document> {
    const response = await fetch(`${API_BASE}/api/v1/employees/${employeeId}/documents/${documentId}`, {
      method: 'DELETE',
      headers: getAuthHeaders(),
    });
    return handleResponse<Document>(response);
  },

  async searchKnowledge(employeeId: string, query: string, topK?: number): Promise<KnowledgeSearchResponse> {
    const params = new URLSearchParams({ query });
    if (topK) {
      params.append('top_k', topK.toString());
    }
    const response = await fetch(`${API_BASE}/api/v1/employees/${employeeId}/knowledge/search?${params.toString()}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<KnowledgeSearchResponse>(response);
  },

  // ──────────────────────────────────────────────────────────
  // Tool System (Phase 4)
  // ──────────────────────────────────────────────────────────
  async listTools(): Promise<ToolListResponse> {
    const response = await fetch(`${API_BASE}/api/v1/tools`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<ToolListResponse>(response);
  },

  async getTool(name: string): Promise<ToolDefinition> {
    const response = await fetch(`${API_BASE}/api/v1/tools/${name}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<ToolDefinition>(response);
  },

  // ──────────────────────────────────────────────────────────
  // Evaluation & Observability (Phase 5)
  // ──────────────────────────────────────────────────────────
  async createEvaluationRun(datasetName?: string): Promise<EvaluationRun> {
    const response = await fetch(`${API_BASE}/api/v1/evaluations/runs`, {
      method: 'POST',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify({ dataset_name: datasetName || 'synthetic_v1' }),
    });
    return handleResponse<EvaluationRun>(response);
  },

  async listEvaluationRuns(): Promise<EvaluationRunListResponse> {
    const response = await fetch(`${API_BASE}/api/v1/evaluations/runs`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<EvaluationRunListResponse>(response);
  },

  async getEvaluationRun(runId: string): Promise<EvaluationRun> {
    const response = await fetch(`${API_BASE}/api/v1/evaluations/runs/${runId}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<EvaluationRun>(response);
  },

  async getEvaluationRunResults(runId: string): Promise<EvaluationCaseResultListResponse> {
    const response = await fetch(`${API_BASE}/api/v1/evaluations/runs/${runId}/results`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<EvaluationCaseResultListResponse>(response);
  },

  async getLatestEvaluationMetrics(): Promise<EvaluationMetricsSummary> {
    const response = await fetch(`${API_BASE}/api/v1/evaluations/metrics`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<EvaluationMetricsSummary>(response);
  },

  async listEvaluationCases(datasetName?: string): Promise<EvaluationCaseListResponse> {
    const query = datasetName ? `?dataset_name=${datasetName}` : '';
    const response = await fetch(`${API_BASE}/api/v1/evaluations/cases${query}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<EvaluationCaseListResponse>(response);
  },

  async getObservabilitySummary(): Promise<ObservabilitySummary> {
    const response = await fetch(`${API_BASE}/api/v1/observability/summary`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<ObservabilitySummary>(response);
  },

  async getLatencyMetrics(): Promise<LatencyMetrics> {
    const response = await fetch(`${API_BASE}/api/v1/observability/latency`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<LatencyMetrics>(response);
  },

  async getErrorMetrics(): Promise<ErrorMetrics> {
    const response = await fetch(`${API_BASE}/api/v1/observability/errors`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<ErrorMetrics>(response);
  },

  async getToolObservability(): Promise<ToolObservability> {
    const response = await fetch(`${API_BASE}/api/v1/observability/tools`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<ToolObservability>(response);
  },

  async getRetrievalObservability(): Promise<RetrievalObservability> {
    const response = await fetch(`${API_BASE}/api/v1/observability/retrieval`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<RetrievalObservability>(response);
  },

  // ──────────────────────────────────────────────────────────
  // Memory Subsystem (Phase 6)
  // ──────────────────────────────────────────────────────────
  async listMemories(employeeId: string, userScopeId?: string, memoryType?: string, status?: string): Promise<MemoryListResponse> {
    const params = new URLSearchParams();
    if (userScopeId) params.append('user_scope_id', userScopeId);
    if (memoryType) params.append('memory_type', memoryType);
    if (status) params.append('status', status);
    const qs = params.toString() ? `?${params.toString()}` : '';
    const response = await fetch(`${API_BASE}/api/v1/employees/${employeeId}/memories${qs}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<MemoryListResponse>(response);
  },

  async createMemory(employeeId: string, data: MemoryCreateInput): Promise<MemoryItem> {
    const response = await fetch(`${API_BASE}/api/v1/employees/${employeeId}/memories`, {
      method: 'POST',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify(data),
    });
    return handleResponse<MemoryItem>(response);
  },

  async updateMemory(employeeId: string, memoryId: string, data: MemoryUpdateInput): Promise<MemoryItem> {
    const response = await fetch(`${API_BASE}/api/v1/employees/${employeeId}/memories/${memoryId}`, {
      method: 'PATCH',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify(data),
    });
    return handleResponse<MemoryItem>(response);
  },

  async deleteMemory(employeeId: string, memoryId: string): Promise<MemoryItem> {
    const response = await fetch(`${API_BASE}/api/v1/employees/${employeeId}/memories/${memoryId}`, {
      method: 'DELETE',
      headers: getAuthHeaders(),
    });
    return handleResponse<MemoryItem>(response);
  },

  async searchMemories(employeeId: string, query: string, userScopeId?: string, topK?: number): Promise<MemorySearchResponse> {
    const response = await fetch(`${API_BASE}/api/v1/employees/${employeeId}/memories/search`, {
      method: 'POST',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify({ query, user_scope_id: userScopeId, top_k: topK || 5 }),
    });
    return handleResponse<MemorySearchResponse>(response);
  },

  async cleanupMemories(employeeId: string): Promise<MemoryCleanupResponse> {
    const response = await fetch(`${API_BASE}/api/v1/employees/${employeeId}/memories/cleanup`, {
      method: 'POST',
      headers: getAuthHeaders(),
    });
    return handleResponse<MemoryCleanupResponse>(response);
  },

  // ──────────────────────────────────────────────────────────
  // Task Planning & Workflow Orchestration (Phase 7)
  // ──────────────────────────────────────────────────────────
  async listTasks(employeeId?: string, status?: string): Promise<TaskListResponse> {
    const params = new URLSearchParams();
    if (employeeId) params.append('employee_id', employeeId);
    if (status) params.append('status', status);
    const qs = params.toString() ? `?${params.toString()}` : '';
    const response = await fetch(`${API_BASE}/api/v1/tasks${qs}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<TaskListResponse>(response);
  },

  async getTask(taskId: string): Promise<TaskItem> {
    const response = await fetch(`${API_BASE}/api/v1/tasks/${taskId}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<TaskItem>(response);
  },

  async createTask(data: TaskCreateInput): Promise<TaskItem> {
    const response = await fetch(`${API_BASE}/api/v1/tasks`, {
      method: 'POST',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify(data),
    });
    return handleResponse<TaskItem>(response);
  },

  async planTask(taskId: string): Promise<TaskPlanResponse> {
    const response = await fetch(`${API_BASE}/api/v1/tasks/${taskId}/plan`, {
      method: 'POST',
      headers: getAuthHeaders(),
    });
    return handleResponse<TaskPlanResponse>(response);
  },

  async executeTask(taskId: string): Promise<TaskItem> {
    const response = await fetch(`${API_BASE}/api/v1/tasks/${taskId}/execute`, {
      method: 'POST',
      headers: getAuthHeaders(),
    });
    return handleResponse<TaskItem>(response);
  },

  async pauseTask(taskId: string): Promise<TaskItem> {
    const response = await fetch(`${API_BASE}/api/v1/tasks/${taskId}/pause`, {
      method: 'POST',
      headers: getAuthHeaders(),
    });
    return handleResponse<TaskItem>(response);
  },

  async resumeTask(taskId: string): Promise<TaskItem> {
    const response = await fetch(`${API_BASE}/api/v1/tasks/${taskId}/resume`, {
      method: 'POST',
      headers: getAuthHeaders(),
    });
    return handleResponse<TaskItem>(response);
  },

  async cancelTask(taskId: string): Promise<TaskItem> {
    const response = await fetch(`${API_BASE}/api/v1/tasks/${taskId}/cancel`, {
      method: 'POST',
      headers: getAuthHeaders(),
    });
    return handleResponse<TaskItem>(response);
  },

  async listTaskSteps(taskId: string): Promise<TaskStepListResponse> {
    const response = await fetch(`${API_BASE}/api/v1/tasks/${taskId}/steps`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<TaskStepListResponse>(response);
  },

  async getTaskProgress(taskId: string): Promise<TaskProgressResponse> {
    const response = await fetch(`${API_BASE}/api/v1/tasks/${taskId}/progress`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<TaskProgressResponse>(response);
  },

  async approveStep(taskId: string, stepId: string, notes?: string): Promise<TaskItem> {
    const response = await fetch(`${API_BASE}/api/v1/tasks/${taskId}/steps/${stepId}/approve`, {
      method: 'POST',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify({ notes }),
    });
    return handleResponse<TaskItem>(response);
  },

  async rejectStep(taskId: string, stepId: string, reason?: string): Promise<TaskItem> {
    const response = await fetch(`${API_BASE}/api/v1/tasks/${taskId}/steps/${stepId}/reject`, {
      method: 'POST',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify({ reason }),
    });
    return handleResponse<TaskItem>(response);
  },

  async listApprovals(taskId?: string, status?: string): Promise<ApprovalListResponse> {
    const params = new URLSearchParams();
    if (taskId) params.append('task_id', taskId);
    if (status) params.append('status', status);
    const qs = params.toString() ? `?${params.toString()}` : '';
    const response = await fetch(`${API_BASE}/api/v1/tasks/approvals${qs}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<ApprovalListResponse>(response);
  },

  // ──────────────────────────────────────────────────────────
  // Guardrails, Safety & Review Queue (Phase 8)
  // ──────────────────────────────────────────────────────────
  async listGuardrailEvents(employeeId?: string, decision?: string, category?: string): Promise<GuardrailEventListResponse> {
    const params = new URLSearchParams();
    if (employeeId) params.append('employee_id', employeeId);
    if (decision) params.append('decision', decision);
    if (category) params.append('category', category);
    const qs = params.toString() ? `?${params.toString()}` : '';
    const response = await fetch(`${API_BASE}/api/v1/guardrails/events${qs}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<GuardrailEventListResponse>(response);
  },

  async getGuardrailMetrics(employeeId?: string): Promise<GuardrailMetricsSummary> {
    const query = employeeId ? `?employee_id=${employeeId}` : '';
    const response = await fetch(`${API_BASE}/api/v1/guardrails/metrics${query}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<GuardrailMetricsSummary>(response);
  },

  async listReviews(employeeId?: string, status?: string): Promise<ReviewRequestListResponse> {
    const params = new URLSearchParams();
    if (employeeId) params.append('employee_id', employeeId);
    if (status) params.append('status', status);
    const qs = params.toString() ? `?${params.toString()}` : '';
    const response = await fetch(`${API_BASE}/api/v1/reviews${qs}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<ReviewRequestListResponse>(response);
  },

  async getReview(reviewId: string): Promise<ReviewRequestItem> {
    const response = await fetch(`${API_BASE}/api/v1/reviews/${reviewId}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<ReviewRequestItem>(response);
  },

  async approveReview(reviewId: string, reason?: string): Promise<ReviewRequestItem> {
    const response = await fetch(`${API_BASE}/api/v1/reviews/${reviewId}/approve`, {
      method: 'POST',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify({ reason: reason || 'Approved by operator' }),
    });
    return handleResponse<ReviewRequestItem>(response);
  },

  async rejectReview(reviewId: string, reason?: string): Promise<ReviewRequestItem> {
    const response = await fetch(`${API_BASE}/api/v1/reviews/${reviewId}/reject`, {
      method: 'POST',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify({ reason: reason || 'Rejected by operator' }),
    });
    return handleResponse<ReviewRequestItem>(response);
  },

  async evaluateGuardrailInput(content: string, employeeId: string): Promise<any> {
    const response = await fetch(`${API_BASE}/api/v1/guardrails/evaluate/input`, {
      method: 'POST',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify({ content, employee_id: employeeId }),
    });
    return handleResponse<any>(response);
  },

  async evaluateGuardrailOutput(content: string, employeeId: string): Promise<any> {
    const response = await fetch(`${API_BASE}/api/v1/guardrails/evaluate/output`, {
      method: 'POST',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify({ content, employee_id: employeeId }),
    });
    return handleResponse<any>(response);
  },

  // ──────────────────────────────────────────────────────────
  // Enterprise Integrations & Connectors (Phase 10)
  // ──────────────────────────────────────────────────────────
  async listConnectorCatalog(): Promise<ConnectorCatalogResponse> {
    const response = await fetch(`${API_BASE}/api/v1/connectors`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<ConnectorCatalogResponse>(response);
  },

  async getConnectorCatalogItem(connectorType: string): Promise<ConnectorCatalogItem> {
    const response = await fetch(`${API_BASE}/api/v1/connectors/${connectorType}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<ConnectorCatalogItem>(response);
  },

  async listOrganizationConnectors(orgId: string): Promise<ConnectorConnectionListResponse> {
    const response = await fetch(`${API_BASE}/api/v1/organizations/${orgId}/connectors`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<ConnectorConnectionListResponse>(response);
  },

  async createOrganizationConnector(
    orgId: string,
    payload: ConnectorConnectionCreatePayload
  ): Promise<ConnectorConnection> {
    const response = await fetch(`${API_BASE}/api/v1/organizations/${orgId}/connectors`, {
      method: 'POST',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify(payload),
    });
    return handleResponse<ConnectorConnection>(response);
  },

  async getOrganizationConnector(orgId: string, connId: string): Promise<ConnectorConnection> {
    const response = await fetch(`${API_BASE}/api/v1/organizations/${orgId}/connectors/${connId}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<ConnectorConnection>(response);
  },

  async updateOrganizationConnector(
    orgId: string,
    connId: string,
    payload: ConnectorConnectionUpdatePayload
  ): Promise<ConnectorConnection> {
    const response = await fetch(`${API_BASE}/api/v1/organizations/${orgId}/connectors/${connId}`, {
      method: 'PATCH',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify(payload),
    });
    return handleResponse<ConnectorConnection>(response);
  },

  async disconnectOrganizationConnector(orgId: string, connId: string): Promise<ConnectorConnection> {
    const response = await fetch(`${API_BASE}/api/v1/organizations/${orgId}/connectors/${connId}/disconnect`, {
      method: 'POST',
      headers: getAuthHeaders(),
    });
    return handleResponse<ConnectorConnection>(response);
  },

  async healthCheckOrganizationConnector(orgId: string, connId: string): Promise<any> {
    const response = await fetch(`${API_BASE}/api/v1/organizations/${orgId}/connectors/${connId}/health`, {
      method: 'POST',
      headers: getAuthHeaders(),
    });
    return handleResponse<any>(response);
  },

  async deleteOrganizationConnector(orgId: string, connId: string): Promise<{ message: string; deleted: boolean }> {
    const response = await fetch(`${API_BASE}/api/v1/organizations/${orgId}/connectors/${connId}`, {
      method: 'DELETE',
      headers: getAuthHeaders(),
    });
    return handleResponse<{ message: string; deleted: boolean }>(response);
  },

  async listConnectorAuditLogs(
    orgId: string,
    connId?: string,
    connectorType?: string
  ): Promise<ConnectorAuditListResponse> {
    const params = new URLSearchParams();
    if (connId) params.append('conn_id', connId);
    if (connectorType) params.append('connector_type', connectorType);
    const qs = params.toString() ? `?${params.toString()}` : '';

    const response = await fetch(`${API_BASE}/api/v1/organizations/${orgId}/connectors/audit${qs}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<ConnectorAuditListResponse>(response);
  },

  async startOAuthFlow(connectorType: string, orgId: string, redirectUri?: string): Promise<OAuthStartResponse> {
    const params = new URLSearchParams({ org_id: orgId });
    if (redirectUri) params.append('redirect_uri', redirectUri);
    const response = await fetch(`${API_BASE}/api/v1/connectors/${connectorType}/oauth/start?${params.toString()}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<OAuthStartResponse>(response);
  },

  async listEmployeeConnectorPermissions(employeeId: string): Promise<EmployeeConnectorPermissionListResponse> {
    const response = await fetch(`${API_BASE}/api/v1/employees/${employeeId}/connectors`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<EmployeeConnectorPermissionListResponse>(response);
  },

  async assignEmployeeConnectorPermission(
    employeeId: string,
    payload: EmployeeConnectorPermissionCreatePayload
  ): Promise<EmployeeConnectorPermission> {
    const response = await fetch(`${API_BASE}/api/v1/employees/${employeeId}/connectors`, {
      method: 'POST',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify(payload),
    });
    return handleResponse<EmployeeConnectorPermission>(response);
  },

  async updateEmployeeConnectorPermission(
    employeeId: string,
    permId: string,
    enabled: boolean
  ): Promise<EmployeeConnectorPermission> {
    const response = await fetch(`${API_BASE}/api/v1/employees/${employeeId}/connectors/${permId}`, {
      method: 'PATCH',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify({ enabled }),
    });
    return handleResponse<EmployeeConnectorPermission>(response);
  },

  async revokeEmployeeConnectorPermission(
    employeeId: string,
    permId: string
  ): Promise<{ message: string; revoked: boolean }> {
    const response = await fetch(`${API_BASE}/api/v1/employees/${employeeId}/connectors/${permId}`, {
      method: 'DELETE',
      headers: getAuthHeaders(),
    });
    return handleResponse<{ message: string; revoked: boolean }>(response);
  },

  // ──────────────────────────────────────────────────────────
  // Analytics & Organizational Intelligence (Phase 11)
  // ──────────────────────────────────────────────────────────
  async getAnalyticsOverview(window?: string, startDate?: string, endDate?: string): Promise<ExecutiveOverviewData> {
    const query = buildAnalyticsQuery(window, startDate, endDate);
    const response = await fetch(`${API_BASE}/api/v1/analytics/overview${query}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<ExecutiveOverviewData>(response);
  },

  async getTaskAnalytics(window?: string, startDate?: string, endDate?: string): Promise<TaskAnalyticsData> {
    const query = buildAnalyticsQuery(window, startDate, endDate);
    const response = await fetch(`${API_BASE}/api/v1/analytics/tasks${query}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<TaskAnalyticsData>(response);
  },

  async getEmployeeAnalytics(window?: string, startDate?: string, endDate?: string): Promise<EmployeeAnalyticsData> {
    const query = buildAnalyticsQuery(window, startDate, endDate);
    const response = await fetch(`${API_BASE}/api/v1/analytics/employees${query}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<EmployeeAnalyticsData>(response);
  },

  async getWorkflowAnalytics(window?: string, startDate?: string, endDate?: string): Promise<WorkflowAnalyticsData> {
    const query = buildAnalyticsQuery(window, startDate, endDate);
    const response = await fetch(`${API_BASE}/api/v1/analytics/workflows${query}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<WorkflowAnalyticsData>(response);
  },

  async getToolAnalytics(window?: string, startDate?: string, endDate?: string): Promise<ToolAnalyticsData> {
    const query = buildAnalyticsQuery(window, startDate, endDate);
    const response = await fetch(`${API_BASE}/api/v1/analytics/tools${query}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<ToolAnalyticsData>(response);
  },

  async getConnectorAnalytics(window?: string, startDate?: string, endDate?: string): Promise<ConnectorAnalyticsData> {
    const query = buildAnalyticsQuery(window, startDate, endDate);
    const response = await fetch(`${API_BASE}/api/v1/analytics/connectors${query}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<ConnectorAnalyticsData>(response);
  },

  async getSafetyAnalytics(window?: string, startDate?: string, endDate?: string): Promise<SafetyAnalyticsData> {
    const query = buildAnalyticsQuery(window, startDate, endDate);
    const response = await fetch(`${API_BASE}/api/v1/analytics/safety${query}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<SafetyAnalyticsData>(response);
  },

  async getMemoryAnalytics(window?: string, startDate?: string, endDate?: string): Promise<MemoryAnalyticsData> {
    const query = buildAnalyticsQuery(window, startDate, endDate);
    const response = await fetch(`${API_BASE}/api/v1/analytics/memory${query}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<MemoryAnalyticsData>(response);
  },

  async getReviewAnalytics(window?: string, startDate?: string, endDate?: string): Promise<ReviewAnalyticsData> {
    const query = buildAnalyticsQuery(window, startDate, endDate);
    const response = await fetch(`${API_BASE}/api/v1/analytics/reviews${query}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<ReviewAnalyticsData>(response);
  },

  async getReliabilityAnalytics(window?: string, startDate?: string, endDate?: string): Promise<ReliabilityAnalyticsData> {
    const query = buildAnalyticsQuery(window, startDate, endDate);
    const response = await fetch(`${API_BASE}/api/v1/analytics/reliability${query}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<ReliabilityAnalyticsData>(response);
  },

  async getUsageAnalytics(window?: string, startDate?: string, endDate?: string): Promise<UsageAnalyticsData> {
    const query = buildAnalyticsQuery(window, startDate, endDate);
    const response = await fetch(`${API_BASE}/api/v1/analytics/usage${query}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<UsageAnalyticsData>(response);
  },

  async getTrendsAnalytics(window?: string, startDate?: string, endDate?: string): Promise<TrendsAnalyticsData> {
    const query = buildAnalyticsQuery(window, startDate, endDate);
    const response = await fetch(`${API_BASE}/api/v1/analytics/trends${query}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<TrendsAnalyticsData>(response);
  },

  async listAnalyticsInsights(status?: string, severity?: string, limit: number = 50): Promise<InsightListResponse> {
    const params = new URLSearchParams();
    if (status) params.append('status', status);
    if (severity) params.append('severity', severity);
    if (limit) params.append('limit', String(limit));
    const query = params.toString() ? `?${params.toString()}` : '';
    const response = await fetch(`${API_BASE}/api/v1/analytics/insights${query}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<InsightListResponse>(response);
  },

  async updateAnalyticsInsightStatus(insightId: string, status: string): Promise<InsightItem> {
    const response = await fetch(`${API_BASE}/api/v1/analytics/insights/${insightId}`, {
      method: 'PATCH',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify({ status }),
    });
    return handleResponse<InsightItem>(response);
  },

  async exportAnalyticsReport(
    category: string,
    formatType: 'csv' | 'json' | 'md' = 'json',
    window?: string,
    startDate?: string,
    endDate?: string
  ): Promise<any> {
    const params = new URLSearchParams();
    params.append('category', category);
    params.append('format_type', formatType);
    if (window) params.append('window', window);
    if (startDate) params.append('start_date', startDate);
    if (endDate) params.append('end_date', endDate);

    const response = await fetch(`${API_BASE}/api/v1/analytics/export?${params.toString()}`, {
      headers: getAuthHeaders(),
    });

    if (!response.ok) {
      const err = await response.json().catch(() => ({ detail: response.statusText }));
      throw new Error(err.detail || 'Failed to export analytics report');
    }

    if (formatType === 'csv') {
      return await response.text();
    }
    return await response.json();
  },

  // ──────────────────────────────────────────────────────────
  // SaaS Control Plane & Usage Governance (Phase 12)
  // ──────────────────────────────────────────────────────────
  async getSaaSCatalogPlans(): Promise<PlanCatalogResponse> {
    const response = await fetch(`${API_BASE}/api/v1/saas/plans`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<PlanCatalogResponse>(response);
  },

  async getOrganizationPlan(): Promise<OrganizationPlanAssignmentData> {
    const response = await fetch(`${API_BASE}/api/v1/saas/plan`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<OrganizationPlanAssignmentData>(response);
  },

  async getOrganizationEntitlements(): Promise<EntitlementsResponse> {
    const response = await fetch(`${API_BASE}/api/v1/saas/entitlements`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<EntitlementsResponse>(response);
  },

  async getOrganizationQuotas(): Promise<QuotaSummaryResponse> {
    const response = await fetch(`${API_BASE}/api/v1/saas/quotas`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<QuotaSummaryResponse>(response);
  },

  async getOrganizationUsage(): Promise<UsageSummaryResponse> {
    const response = await fetch(`${API_BASE}/api/v1/saas/usage`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<UsageSummaryResponse>(response);
  },

  async getMetricUsageHistory(metric: string, limit: number = 50): Promise<MetricUsageHistoryResponse> {
    const response = await fetch(`${API_BASE}/api/v1/saas/usage/${metric}?limit=${limit}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<MetricUsageHistoryResponse>(response);
  },

  async getFeatureGates(): Promise<{ organization_id: string; features: Record<string, boolean> }> {
    const response = await fetch(`${API_BASE}/api/v1/saas/features`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<{ organization_id: string; features: Record<string, boolean> }>(response);
  },

  async selectPlan(planCode: string, status: string = 'ACTIVE'): Promise<OrganizationPlanAssignmentData> {
    const response = await fetch(`${API_BASE}/api/v1/saas/plan/select`, {
      method: 'POST',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify({ plan_code: planCode, status }),
    });
    return handleResponse<OrganizationPlanAssignmentData>(response);
  },

  async setQuotaOverrides(
    quotaOverrides?: Record<string, any>,
    entitlementOverrides?: Record<string, any>
  ): Promise<OrganizationPlanAssignmentData> {
    const response = await fetch(`${API_BASE}/api/v1/saas/overrides`, {
      method: 'POST',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify({
        quota_overrides: quotaOverrides,
        entitlement_overrides: entitlementOverrides,
      }),
    });
    return handleResponse<OrganizationPlanAssignmentData>(response);
  },

  async updatePlanStatus(status: string): Promise<OrganizationPlanAssignmentData> {
    const response = await fetch(`${API_BASE}/api/v1/saas/status`, {
      method: 'POST',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify({ status }),
    });
    return handleResponse<OrganizationPlanAssignmentData>(response);
  },

  async listSaaSAuditEvents(limit: number = 50): Promise<SaaSAuditEventListResponse> {
    const response = await fetch(`${API_BASE}/api/v1/saas/audit?limit=${limit}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<SaaSAuditEventListResponse>(response);
  },

  // ──────────────────────────────────────────────────────────
  // Security & Compliance (Phase 14)
  // ──────────────────────────────────────────────────────────
  async getSecurityPosture(): Promise<any> {
    const response = await fetch(`${API_BASE}/api/v1/security/posture`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<any>(response);
  },

  async listSecurityControls(category?: string): Promise<any[]> {
    const url = category ? `${API_BASE}/api/v1/security/controls?category=${category}` : `${API_BASE}/api/v1/security/controls`;
    const response = await fetch(url, {
      headers: getAuthHeaders(),
    });
    return handleResponse<any[]>(response);
  },

  async updateSecurityControl(controlId: string, data: { implementation_status?: string; evidence_reference?: string }): Promise<any> {
    const response = await fetch(`${API_BASE}/api/v1/security/controls/${controlId}`, {
      method: 'PATCH',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify(data),
    });
    return handleResponse<any>(response);
  },

  async listSecurityIncidents(status?: string): Promise<any[]> {
    const url = status ? `${API_BASE}/api/v1/security/incidents?status_filter=${status}` : `${API_BASE}/api/v1/security/incidents`;
    const response = await fetch(url, {
      headers: getAuthHeaders(),
    });
    return handleResponse<any[]>(response);
  },

  async createSecurityIncident(data: { category: string; severity: string; summary: string; details?: any }): Promise<any> {
    const response = await fetch(`${API_BASE}/api/v1/security/incidents`, {
      method: 'POST',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify(data),
    });
    return handleResponse<any>(response);
  },

  async listSecurityReviews(): Promise<any[]> {
    const response = await fetch(`${API_BASE}/api/v1/security/reviews`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<any[]>(response);
  },

  // ──────────────────────────────────────────────────────────
  // Privacy & Data Governance (Phase 14)
  // ──────────────────────────────────────────────────────────
  async getPrivacySettings(): Promise<any> {
    const response = await fetch(`${API_BASE}/api/v1/privacy/settings`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<any>(response);
  },

  async updatePrivacySettings(data: any): Promise<any> {
    const response = await fetch(`${API_BASE}/api/v1/privacy/settings`, {
      method: 'PATCH',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify(data),
    });
    return handleResponse<any>(response);
  },

  async requestPortabilityExport(): Promise<any> {
    const response = await fetch(`${API_BASE}/api/v1/privacy/export`, {
      method: 'POST',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
    });
    return handleResponse<any>(response);
  },

  async listPortabilityExports(): Promise<any[]> {
    const response = await fetch(`${API_BASE}/api/v1/privacy/exports`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<any[]>(response);
  },

  async requestDataDeletion(data: { scope: string; grace_period_days: number }): Promise<any> {
    const response = await fetch(`${API_BASE}/api/v1/privacy/deletion`, {
      method: 'POST',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify(data),
    });
    return handleResponse<any>(response);
  },

  async listDataDeletions(): Promise<any[]> {
    const response = await fetch(`${API_BASE}/api/v1/privacy/deletions`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<any[]>(response);
  },

  // ──────────────────────────────────────────────────────────
  // Customer Experience, Onboarding & Productization (Phase 15)
  // ──────────────────────────────────────────────────────────
  async getOnboardingState(): Promise<any> {
    const response = await fetch(`${API_BASE}/api/v1/onboarding/state`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<any>(response);
  },

  async saveOnboardingStep(stepNumber: number, stepData?: any, useCase?: string): Promise<any> {
    const response = await fetch(`${API_BASE}/api/v1/onboarding/step`, {
      method: 'POST',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify({ step_number: stepNumber, step_data: stepData, use_case: useCase }),
    });
    return handleResponse<any>(response);
  },

  async skipOnboardingStep(stepNumber: number): Promise<any> {
    const response = await fetch(`${API_BASE}/api/v1/onboarding/skip`, {
      method: 'POST',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify({ step_number: stepNumber }),
    });
    return handleResponse<any>(response);
  },

  async completeOnboarding(): Promise<any> {
    const response = await fetch(`${API_BASE}/api/v1/onboarding/complete`, {
      method: 'POST',
      headers: getAuthHeaders(),
    });
    return handleResponse<any>(response);
  },

  async listEmployeeTemplates(): Promise<{ templates: any[] }> {
    const response = await fetch(`${API_BASE}/api/v1/onboarding/templates`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<{ templates: any[] }>(response);
  },

  async globalSearch(query: string, limit?: number): Promise<{ query: string; total_results: number; results: any[] }> {
    const params = new URLSearchParams({ q: query });
    if (limit) params.append('limit', limit.toString());
    const response = await fetch(`${API_BASE}/api/v1/search?${params.toString()}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<{ query: string; total_results: number; results: any[] }>(response);
  },

  async listNotifications(unreadOnly?: boolean): Promise<{ notifications: any[]; unread_count: number }> {
    const params = new URLSearchParams();
    if (unreadOnly) params.append('unread_only', 'true');
    const q = params.toString();
    const response = await fetch(`${API_BASE}/api/v1/notifications${q ? `?${q}` : ''}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<{ notifications: any[]; unread_count: number }>(response);
  },

  async markNotificationRead(notificationId: string): Promise<any> {
    const response = await fetch(`${API_BASE}/api/v1/notifications/${notificationId}/read`, {
      method: 'PATCH',
      headers: getAuthHeaders(),
    });
    return handleResponse<any>(response);
  },

  async markAllNotificationsRead(): Promise<{ updated_count: number; message: string }> {
    const response = await fetch(`${API_BASE}/api/v1/notifications/mark-all-read`, {
      method: 'POST',
      headers: getAuthHeaders(),
    });
    return handleResponse<{ updated_count: number; message: string }>(response);
  },

  async getUserPreferences(): Promise<any> {
    const response = await fetch(`${API_BASE}/api/v1/preferences`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<any>(response);
  },

  async updateUserPreferences(data: any): Promise<any> {
    const response = await fetch(`${API_BASE}/api/v1/preferences`, {
      method: 'PATCH',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify(data),
    });
    return handleResponse<any>(response);
  },

  async listSupportTickets(): Promise<{ tickets: any[] }> {
    const response = await fetch(`${API_BASE}/api/v1/support/tickets`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<{ tickets: any[] }>(response);
  },

  async createSupportTicket(data: { category: string; subject: string; message: string; priority: string }): Promise<any> {
    const response = await fetch(`${API_BASE}/api/v1/support/tickets`, {
      method: 'POST',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify(data),
    });
    return handleResponse<any>(response);
  },

  async submitProductFeedback(data: { category: string; rating?: number | null; comment: string; page_url?: string }): Promise<any> {
    const response = await fetch(`${API_BASE}/api/v1/support/feedback`, {
      method: 'POST',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify(data),
    });
    return handleResponse<any>(response);
  },

  async getFeatureFlags(organizationId?: string): Promise<{ flags: Record<string, boolean> }> {
    const params = new URLSearchParams();
    if (organizationId) params.append('organization_id', organizationId);
    const q = params.toString();
    const response = await fetch(`${API_BASE}/api/v1/feature-flags${q ? `?${q}` : ''}`);
    return handleResponse<{ flags: Record<string, boolean> }>(response);
  },

  async getDemoWorkspaceBundle(): Promise<any> {
    const response = await fetch(`${API_BASE}/api/v1/demo/bundle`);
    return handleResponse<any>(response);
  },

  async getProductAnalytics(): Promise<any> {
    const response = await fetch(`${API_BASE}/api/v1/product-analytics/overview`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<any>(response);
  },

  // ──────────────────────────────────────────────────────────
  // Phase 16: Beta Validation & Production Readiness
  // ──────────────────────────────────────────────────────────
  async getReadinessScorecard(): Promise<any> {
    const response = await fetch(`${API_BASE}/api/v1/release/readiness`);
    return handleResponse<any>(response);
  },

  async runLiveValidation(): Promise<any> {
    const response = await fetch(`${API_BASE}/api/v1/release/validate`, {
      method: 'POST',
      headers: getAuthHeaders(),
    });
    return handleResponse<any>(response);
  },

  async getCostOverview(organizationId?: string): Promise<any> {
    const params = new URLSearchParams();
    if (organizationId) params.append('organization_id', organizationId);
    const q = params.toString();
    const response = await fetch(`${API_BASE}/api/v1/release/cost-overview${q ? `?${q}` : ''}`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<any>(response);
  },

  async getMetricsOverview(): Promise<any> {
    const response = await fetch(`${API_BASE}/api/v1/release/metrics-overview`);
    return handleResponse<any>(response);
  },

  // ──────────────────────────────────────────────────────────
  // Phase 17: Commercial Billing & Subscriptions
  // ──────────────────────────────────────────────────────────
  async getBillingStatus(): Promise<{ provider: string; is_configured: boolean; mode: string; supported_currencies: string[] }> {
    const response = await fetch(`${API_BASE}/api/v1/billing/status`);
    return handleResponse<any>(response);
  },

  async getBillingSubscription(): Promise<any> {
    const response = await fetch(`${API_BASE}/api/v1/billing/subscription`, {
      headers: getAuthHeaders(),
    });
    return handleResponse<any>(response);
  },

  async createCheckoutSession(planCode: string, successUrl?: string, cancelUrl?: string): Promise<{ session_id: string; checkout_url: string; plan_code: string }> {
    const response = await fetch(`${API_BASE}/api/v1/billing/checkout`, {
      method: 'POST',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify({ plan_code: planCode, success_url: successUrl, cancel_url: cancelUrl }),
    });
    return handleResponse<any>(response);
  },

  async createPortalSession(returnUrl?: string): Promise<{ session_id: string; portal_url: string }> {
    const response = await fetch(`${API_BASE}/api/v1/billing/portal`, {
      method: 'POST',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify({ return_url: returnUrl }),
    });
    return handleResponse<any>(response);
  },
};


function buildAnalyticsQuery(window?: string, startDate?: string, endDate?: string): string {
  const params = new URLSearchParams();
  if (window) params.append('window', window);
  if (startDate) params.append('start_date', startDate);
  if (endDate) params.append('end_date', endDate);
  const q = params.toString();
  return q ? `?${q}` : '';
}


export const getHealth = apiService.getHealth;
export const getHealthV1 = apiService.getHealthV1;
export const listEmployees = apiService.listEmployees;
export const getEmployee = apiService.getEmployee;
export const createEmployee = apiService.createEmployee;
export const updateEmployee = apiService.updateEmployee;
export const archiveEmployee = apiService.archiveEmployee;
export const createConversation = apiService.createConversation;
export const listConversations = apiService.listConversations;
export const getConversationMessages = apiService.getConversationMessages;
export const sendMessage = apiService.sendMessage;
export const uploadDocument = apiService.uploadDocument;
export const listDocuments = apiService.listDocuments;
export const getDocument = apiService.getDocument;
export const deleteDocument = apiService.deleteDocument;
export const searchKnowledge = apiService.searchKnowledge;
export const listTools = apiService.listTools;
export const getTool = apiService.getTool;
export const createEvaluationRun = apiService.createEvaluationRun;
export const listEvaluationRuns = apiService.listEvaluationRuns;
export const getEvaluationRun = apiService.getEvaluationRun;
export const getEvaluationRunResults = apiService.getEvaluationRunResults;
export const getLatestEvaluationMetrics = apiService.getLatestEvaluationMetrics;
export const listEvaluationCases = apiService.listEvaluationCases;
export const getObservabilitySummary = apiService.getObservabilitySummary;
export const getLatencyMetrics = apiService.getLatencyMetrics;
export const getErrorMetrics = apiService.getErrorMetrics;
export const getToolObservability = apiService.getToolObservability;
export const getRetrievalObservability = apiService.getRetrievalObservability;
export const listMemories = apiService.listMemories;
export const createMemory = apiService.createMemory;
export const updateMemory = apiService.updateMemory;
export const deleteMemory = apiService.deleteMemory;
export const searchMemories = apiService.searchMemories;
export const cleanupMemories = apiService.cleanupMemories;
export const listTasks = apiService.listTasks;
export const getTask = apiService.getTask;
export const createTask = apiService.createTask;
export const planTask = apiService.planTask;
export const executeTask = apiService.executeTask;
export const pauseTask = apiService.pauseTask;
export const resumeTask = apiService.resumeTask;
export const cancelTask = apiService.cancelTask;
export const listTaskSteps = apiService.listTaskSteps;
export const getTaskProgress = apiService.getTaskProgress;
export const approveStep = apiService.approveStep;
export const rejectStep = apiService.rejectStep;
export const listApprovals = apiService.listApprovals;
export const listGuardrailEvents = apiService.listGuardrailEvents;
export const getGuardrailMetrics = apiService.getGuardrailMetrics;
export const listReviews = apiService.listReviews;
export const getReview = apiService.getReview;
export const approveReview = apiService.approveReview;
export const rejectReview = apiService.rejectReview;
export const evaluateGuardrailInput = apiService.evaluateGuardrailInput;
export const evaluateGuardrailOutput = apiService.evaluateGuardrailOutput;
export const registerUser = apiService.register;
export const loginUser = apiService.login;
export const refreshSession = apiService.refreshSession;
export const logoutUser = apiService.logout;
export const getCurrentUser = apiService.getCurrentUser;
export const updateUserProfile = apiService.updateUserProfile;
export const listOrganizations = apiService.listOrganizations;
export const createOrganization = apiService.createOrganization;
export const getOrganization = apiService.getOrganization;
export const updateOrganization = apiService.updateOrganization;
export const listOrganizationMembers = apiService.listOrganizationMembers;
export const addOrganizationMember = apiService.addOrganizationMember;
export const updateMemberRole = apiService.updateMemberRole;
export const removeOrganizationMember = apiService.removeOrganizationMember;
export const listConnectorCatalog = apiService.listConnectorCatalog;
export const getConnectorCatalogItem = apiService.getConnectorCatalogItem;
export const listOrganizationConnectors = apiService.listOrganizationConnectors;
export const createOrganizationConnector = apiService.createOrganizationConnector;
export const getOrganizationConnector = apiService.getOrganizationConnector;
export const updateOrganizationConnector = apiService.updateOrganizationConnector;
export const disconnectOrganizationConnector = apiService.disconnectOrganizationConnector;
export const healthCheckOrganizationConnector = apiService.healthCheckOrganizationConnector;
export const deleteOrganizationConnector = apiService.deleteOrganizationConnector;
export const listConnectorAuditLogs = apiService.listConnectorAuditLogs;
export const startOAuthFlow = apiService.startOAuthFlow;
export const listEmployeeConnectorPermissions = apiService.listEmployeeConnectorPermissions;
export const assignEmployeeConnectorPermission = apiService.assignEmployeeConnectorPermission;
export const updateEmployeeConnectorPermission = apiService.updateEmployeeConnectorPermission;
export const revokeEmployeeConnectorPermission = apiService.revokeEmployeeConnectorPermission;
export const getAnalyticsOverview = apiService.getAnalyticsOverview;
export const getTaskAnalytics = apiService.getTaskAnalytics;
export const getEmployeeAnalytics = apiService.getEmployeeAnalytics;
export const getWorkflowAnalytics = apiService.getWorkflowAnalytics;
export const getToolAnalytics = apiService.getToolAnalytics;
export const getConnectorAnalytics = apiService.getConnectorAnalytics;
export const getSafetyAnalytics = apiService.getSafetyAnalytics;
export const getMemoryAnalytics = apiService.getMemoryAnalytics;
export const getReviewAnalytics = apiService.getReviewAnalytics;
export const getReliabilityAnalytics = apiService.getReliabilityAnalytics;
export const getUsageAnalytics = apiService.getUsageAnalytics;
export const getTrendsAnalytics = apiService.getTrendsAnalytics;
export const listAnalyticsInsights = apiService.listAnalyticsInsights;
export const updateAnalyticsInsightStatus = apiService.updateAnalyticsInsightStatus;
export const exportAnalyticsReport = apiService.exportAnalyticsReport;
export const getSaaSCatalogPlans = apiService.getSaaSCatalogPlans;
export const getOrganizationPlan = apiService.getOrganizationPlan;
export const getOrganizationEntitlements = apiService.getOrganizationEntitlements;
export const getOrganizationQuotas = apiService.getOrganizationQuotas;
export const getOrganizationUsage = apiService.getOrganizationUsage;
export const getMetricUsageHistory = apiService.getMetricUsageHistory;
export const getFeatureGates = apiService.getFeatureGates;
export const selectPlan = apiService.selectPlan;
export const setQuotaOverrides = apiService.setQuotaOverrides;
export const listSaaSAuditEvents = apiService.listSaaSAuditEvents;
export const getSecurityPosture = apiService.getSecurityPosture;
export const listSecurityControls = apiService.listSecurityControls;
export const updateSecurityControl = apiService.updateSecurityControl;
export const listSecurityIncidents = apiService.listSecurityIncidents;
export const createSecurityIncident = apiService.createSecurityIncident;
export const listSecurityReviews = apiService.listSecurityReviews;
export const getPrivacySettings = apiService.getPrivacySettings;
export const updatePrivacySettings = apiService.updatePrivacySettings;
export const requestPortabilityExport = apiService.requestPortabilityExport;
export const listPortabilityExports = apiService.listPortabilityExports;
export const requestDataDeletion = apiService.requestDataDeletion;
export const listDataDeletions = apiService.listDataDeletions;
export const getOnboardingState = apiService.getOnboardingState;
export const saveOnboardingStep = apiService.saveOnboardingStep;
export const skipOnboardingStep = apiService.skipOnboardingStep;
export const completeOnboarding = apiService.completeOnboarding;
export const listEmployeeTemplates = apiService.listEmployeeTemplates;
export const globalSearch = apiService.globalSearch;
export const listNotifications = apiService.listNotifications;
export const markNotificationRead = apiService.markNotificationRead;
export const markAllNotificationsRead = apiService.markAllNotificationsRead;
export const getUserPreferences = apiService.getUserPreferences;
export const updateUserPreferences = apiService.updateUserPreferences;
export const listSupportTickets = apiService.listSupportTickets;
export const createSupportTicket = apiService.createSupportTicket;
export const submitProductFeedback = apiService.submitProductFeedback;
export const getFeatureFlags = apiService.getFeatureFlags;
export const getDemoWorkspaceBundle = apiService.getDemoWorkspaceBundle;
export const getProductAnalytics = apiService.getProductAnalytics;
export const getReadinessScorecard = apiService.getReadinessScorecard;
export const runLiveValidation = apiService.runLiveValidation;
export const getCostOverview = apiService.getCostOverview;
export const getMetricsOverview = apiService.getMetricsOverview;
export const getBillingStatus = apiService.getBillingStatus;
export const getBillingSubscription = apiService.getBillingSubscription;
export const createCheckoutSession = apiService.createCheckoutSession;
export const createPortalSession = apiService.createPortalSession;

export interface GatewayKeyItem {
  key_id: string;
  provider: string;
  label: string;
  priority: number;
  status: string;
  masked_key: string;
  total_requests: number;
  total_failures: number;
  last_used_at?: number | null;
  cooldown_remaining_seconds: number;
  last_error?: string | null;
}

export interface GatewayKeyCreateInput {
  provider: string;
  api_key: string;
  label?: string;
  priority?: number;
}

export const listGatewayKeys = async (): Promise<GatewayKeyItem[]> => {
  const response = await fetch(`${API_BASE}/api/v1/gateway/keys`, {
    headers: getAuthHeaders(),
  });
  return handleResponse<GatewayKeyItem[]>(response);
};

export const addGatewayKey = async (payload: GatewayKeyCreateInput): Promise<GatewayKeyItem> => {
  const response = await fetch(`${API_BASE}/api/v1/gateway/keys`, {
    method: 'POST',
    headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
    body: JSON.stringify(payload),
  });
  return handleResponse<GatewayKeyItem>(response);
};

export const deleteGatewayKey = async (keyId: string): Promise<{ message: string; key_id: string }> => {
  const response = await fetch(`${API_BASE}/api/v1/gateway/keys/${keyId}`, {
    method: 'DELETE',
    headers: getAuthHeaders(),
  });
  return handleResponse<{ message: string; key_id: string }>(response);
};

export const testGatewayKey = async (keyId: string): Promise<{
  key_id: string;
  masked_key: string;
  provider: string;
  status: string;
  is_operational: boolean;
  message: string;
}> => {
  const response = await fetch(`${API_BASE}/api/v1/gateway/keys/${keyId}/test`, {
    method: 'POST',
    headers: getAuthHeaders(),
  });
  return handleResponse<{
    key_id: string;
    masked_key: string;
    provider: string;
    status: string;
    is_operational: boolean;
    message: string;
  }>(response);
};

// ==========================================
// Admin & Interactive Test Studio API Calls
// ==========================================

export const getAdminStats = async (): Promise<AdminDatasetStats> => {
  const response = await fetch(`${API_BASE}/api/v1/admin/stats`, {
    method: 'GET',
    headers: getAuthHeaders(),
  });
  return handleResponse<AdminDatasetStats>(response);
};

export const seedAdminDataset = async (datasetType: string = 'enterprise_demo'): Promise<AdminSeedResponse> => {
  const response = await fetch(`${API_BASE}/api/v1/admin/seed`, {
    method: 'POST',
    headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
    body: JSON.stringify({ dataset_type: datasetType }),
  });
  return handleResponse<AdminSeedResponse>(response);
};

export const resetAdminDatabase = async (): Promise<{ message: string; status: string }> => {
  const response = await fetch(`${API_BASE}/api/v1/admin/reset`, {
    method: 'POST',
    headers: getAuthHeaders(),
  });
  return handleResponse<{ message: string; status: string }>(response);
};

export const testAdminConnector = async (payload: AdminConnectorTestPayload): Promise<AdminConnectorTestResponse> => {
  const response = await fetch(`${API_BASE}/api/v1/admin/test-connector`, {
    method: 'POST',
    headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
    body: JSON.stringify(payload),
  });
  return handleResponse<AdminConnectorTestResponse>(response);
};

export const runAdminSystemTest = async (testId: string, params: Record<string, any> = {}): Promise<SystemTestResult> => {
  const response = await fetch(`${API_BASE}/api/v1/admin/run-test`, {
    method: 'POST',
    headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
    body: JSON.stringify({ test_id: testId, params }),
  });
  return handleResponse<SystemTestResult>(response);
};

export const runAllAdminSystemTests = async (): Promise<AllSystemTestsResponse> => {
  const response = await fetch(`${API_BASE}/api/v1/admin/run-all-tests`, {
    method: 'POST',
    headers: getAuthHeaders(),
  });
  return handleResponse<AllSystemTestsResponse>(response);
};

export const getAdminDeploymentConfig = async (): Promise<AdminDeploymentConfigResponse> => {
  const response = await fetch(`${API_BASE}/api/v1/admin/deployment-config`, {
    method: 'GET',
    headers: getAuthHeaders(),
  });
  return handleResponse<AdminDeploymentConfigResponse>(response);
};









