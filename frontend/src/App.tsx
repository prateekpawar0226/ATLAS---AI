import React, { useState, useEffect, useCallback } from 'react';
import { AuthProvider, useAuth } from './auth/AuthContext';
import { LandingPage } from './pages/LandingPage';
import { ApplicationShell } from './components/ApplicationShell';
import { OnboardingWizard } from './components/OnboardingWizard';
import { AuthModal } from './components/AuthModal';
import { EmployeeList } from './components/EmployeeList';
import { ConversationWorkspace } from './components/ConversationWorkspace';
import { ObservabilityDashboard } from './components/ObservabilityDashboard';
import { TaskCenter } from './components/TaskCenter';
import { SafetyCenter } from './components/SafetyCenter';
import { ConnectorCenter } from './components/ConnectorCenter';
import { AnalyticsCenter } from './components/AnalyticsCenter';
import { SaaSControlCenter } from './components/SaaSControlCenter';
import { PrivacyCenter } from './components/PrivacyCenter';
import { OrganizationSettings } from './components/OrganizationSettings';
import { KnowledgeManager } from './components/KnowledgeManager';
import { SystemStatus } from './components/SystemStatus';
import { BetaReadinessCenter } from './components/BetaReadinessCenter';
import { EmployeeConnectorModal } from './components/EmployeeConnectorModal';
import { CreateEmployeeModal } from './components/CreateEmployeeModal';
import { VisualWorkflowBuilder } from './components/VisualWorkflowBuilder';
import { ScheduledCronCenter } from './components/ScheduledCronCenter';
import { AdminTestStudio } from './components/AdminTestStudio';
import {
  getHealth,
  listEmployees,
  archiveEmployee,
  getOnboardingState,
  listNotifications,
  listApprovals,
} from './services/api';
import { HealthCheckState, Employee } from './types';

const MainAppContent: React.FC = () => {
  const { user, currentOrg, isAuthenticated, isLoading: isAuthLoading, loginAsGuest, logout } = useAuth();
  const [isDemoMode, setIsDemoMode] = useState(false);
  const [isAuthModalOpen, setIsAuthModalOpen] = useState(false);
  const [isOnboardingOpen, setIsOnboardingOpen] = useState(false);
  const [activeTab, setActiveTab] = useState<string>('employees');

  const [healthState, setHealthState] = useState<HealthCheckState>({
    data: null,
    isLoading: true,
    error: null,
    lastChecked: null,
    clientLatencyMs: null,
  });

  const [employees, setEmployees] = useState<Employee[]>([]);
  const [selectedEmployee, setSelectedEmployee] = useState<Employee | null>(null);
  const [isLoadingEmployees, setIsLoadingEmployees] = useState(false);
  const [isCreateModalOpen, setIsCreateModalOpen] = useState(false);
  const [isConnectorModalOpen, setIsConnectorModalOpen] = useState(false);
  const [employeeToEdit, setEmployeeToEdit] = useState<Employee | null>(null);
  const [unreadNotificationsCount, setUnreadNotificationsCount] = useState(0);
  const [pendingApprovalsCount, setPendingApprovalsCount] = useState(0);

  const checkHealth = useCallback(async () => {
    setHealthState((prev) => ({ ...prev, isLoading: true }));
    const startTime = Date.now();
    try {
      const data = await getHealth();
      const latencyMs = Date.now() - startTime;
      setHealthState({
        data,
        isLoading: false,
        error: null,
        lastChecked: new Date(),
        clientLatencyMs: latencyMs,
      });
    } catch (err: any) {
      setHealthState({
        data: null,
        isLoading: false,
        error: err.message || 'Failed to connect to backend',
        lastChecked: new Date(),
        clientLatencyMs: null,
      });
    }
  }, []);

  const loadEmployees = useCallback(async () => {
    setIsLoadingEmployees(true);
    try {
      const emps = await listEmployees();
      setEmployees(emps);
      if (emps.length > 0 && (!selectedEmployee || !emps.find((e: Employee) => e.id === selectedEmployee.id))) {
        const firstActive = emps.find((e: Employee) => e.status === 'active') || emps[0];
        setSelectedEmployee(firstActive);
      }
    } catch {
      // Backend may be unauthenticated
    } finally {
      setIsLoadingEmployees(false);
    }
  }, [selectedEmployee]);

  const loadTelemetry = useCallback(async () => {
    if (!isAuthenticated && !isDemoMode) return;
    try {
      const notifRes = await listNotifications(true);
      if (notifRes && notifRes.unread_count !== undefined) {
        setUnreadNotificationsCount(notifRes.unread_count);
      }
    } catch {}

    try {
      const approvRes = await listApprovals(undefined, 'PENDING');
      if (approvRes && approvRes.approvals) {
        setPendingApprovalsCount(approvRes.approvals.length);
      }
    } catch {}
  }, [isAuthenticated, isDemoMode]);

  useEffect(() => {
    checkHealth();
    if (isAuthenticated || isDemoMode) {
      loadEmployees();
      loadTelemetry();
    }
    const interval = setInterval(() => {
      checkHealth();
      if (isAuthenticated || isDemoMode) loadTelemetry();
    }, 20000);
    return () => clearInterval(interval);
  }, [checkHealth, loadEmployees, loadTelemetry, isAuthenticated, isDemoMode, currentOrg]);

  // Check onboarding completion on initial authenticated load
  useEffect(() => {
    async function checkOnboarding() {
      if (isAuthenticated && !isDemoMode) {
        try {
          const state = await getOnboardingState();
          if (state && !state.is_completed) {
            setIsOnboardingOpen(true);
          }
        } catch (err) {
          console.warn('Could not check onboarding state:', err);
        }
      }
    }
    checkOnboarding();
  }, [isAuthenticated, isDemoMode]);

  const handleCreateSuccess = (savedEmployee: Employee) => {
    loadEmployees();
    setSelectedEmployee(savedEmployee);
  };

  const handleArchive = async (emp: Employee) => {
    if (window.confirm(`Are you sure you want to archive ${emp.name}?`)) {
      try {
        const updated = await archiveEmployee(emp.id);
        setEmployees((prev: Employee[]) => prev.map((e: Employee) => (e.id === updated.id ? updated : e)));
        if (selectedEmployee?.id === updated.id) {
          setSelectedEmployee(updated);
        }
      } catch (err: any) {
        alert(err.message || 'Failed to archive employee.');
      }
    }
  };

  // Initial session restoration loading state
  if (isAuthLoading) {
    return (
      <div style={{ display: 'flex', height: '100vh', width: '100vw', alignItems: 'center', justifyContent: 'center', background: '#f8f9fa' }}>
        <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '1rem' }}>
          <div style={{ width: '36px', height: '36px', border: '3px solid #e8f0fe', borderTopColor: '#1a73e8', borderRadius: '50%', animation: 'spin 0.8s linear infinite' }} />
          <span style={{ fontSize: '0.9rem', color: '#5f6368', fontWeight: 500 }}>Initializing ATLAS OS...</span>
        </div>
      </div>
    );
  }

  // If visitor is not authenticated and not in Demo Mode, render Landing Page
  if (!isAuthenticated && !isDemoMode) {
    return (
      <>
        <LandingPage
          onGetStarted={() => setIsAuthModalOpen(true)}
          onExploreDemo={() => {
            setIsDemoMode(true);
            loadEmployees();
          }}
          onGuestLogin={async () => {
            try {
              await loginAsGuest();
            } catch (err: any) {
              alert(err?.message || 'Guest login failed. If the server is waking up, please wait a few seconds and try again.');
            }
          }}
          onLogin={() => setIsAuthModalOpen(true)}
        />
        <AuthModal
          isOpen={isAuthModalOpen}
          onClose={() => setIsAuthModalOpen(false)}
        />
      </>
    );
  }

  return (
    <>
      <ApplicationShell
        activeTab={activeTab}
        onTabChange={(tab) => setActiveTab(tab)}
        currentUser={user ? { ...user, role: currentOrg?.role || 'MEMBER' } : (isDemoMode ? { display_name: 'Demo Executive', email: 'demo@acme.example', role: 'OWNER' } : undefined)}
        activeOrg={currentOrg ? { name: currentOrg.organization_name } : (isDemoMode ? { name: 'Acme Global Dynamics (Demo)' } : undefined)}
        isDemoMode={isDemoMode}
        onExitDemo={() => setIsDemoMode(false)}
        onLogout={() => {
          if (isDemoMode) setIsDemoMode(false);
          else logout();
        }}
        unreadNotificationsCount={unreadNotificationsCount}
        pendingApprovalsCount={pendingApprovalsCount}
      >
        {activeTab === 'employees' && (
          <div className="workspace-layout">
            <EmployeeList
              employees={employees}
              selectedEmployee={selectedEmployee}
              onSelectEmployee={setSelectedEmployee}
              onOpenCreateModal={() => {
                setEmployeeToEdit(null);
                setIsCreateModalOpen(true);
              }}
              onOpenEditModal={(emp) => {
                setEmployeeToEdit(emp);
                setIsCreateModalOpen(true);
              }}
              onOpenConnectorModal={(emp) => {
                setSelectedEmployee(emp);
                setIsConnectorModalOpen(true);
              }}
              onArchiveEmployee={handleArchive}
              isLoading={isLoadingEmployees}
            />

            <ConversationWorkspace employee={selectedEmployee} />
          </div>
        )}

        {activeTab === 'tasks' && (
          <TaskCenter
            employees={employees}
            selectedEmployee={selectedEmployee}
          />
        )}

        {activeTab === 'workflows' && (
          <VisualWorkflowBuilder />
        )}

        {activeTab === 'schedules' && (
          <ScheduledCronCenter />
        )}

        {activeTab === 'knowledge' && (
          <KnowledgeManager
            employees={employees}
            selectedEmployee={selectedEmployee}
            onSelectEmployee={setSelectedEmployee}
            isModal={false}
          />
        )}

        {activeTab === 'connectors' && (
          <div className="content-container">
            <ConnectorCenter />
          </div>
        )}

        {activeTab === 'analytics' && (
          <div className="content-container">
            <AnalyticsCenter />
          </div>
        )}

        {activeTab === 'safety' && (
          <SafetyCenter selectedEmployeeId={selectedEmployee?.id} />
        )}

        {activeTab === 'audit' && (
          <ObservabilityDashboard />
        )}

        {activeTab === 'organization' && (
          <div className="content-container">
            <OrganizationSettings
              isOpen={true}
              onClose={() => setActiveTab('employees')}
            />
          </div>
        )}

        {activeTab === 'plans' && (
          <div className="content-container">
            <SaaSControlCenter />
          </div>
        )}

        {activeTab === 'security' && (
          <div className="content-container">
            <PrivacyCenter />
          </div>
        )}

        {activeTab === 'privacy' && (
          <div className="content-container">
            <PrivacyCenter />
          </div>
        )}

        {activeTab === 'admin_test' && (
          <div className="content-container">
            <AdminTestStudio />
          </div>
        )}

        {activeTab === 'readiness' && (
          <div className="content-container">
            <BetaReadinessCenter />
          </div>
        )}

        {activeTab === 'system' && (
          <div className="content-container">
            <SystemStatus state={healthState} />
          </div>
        )}
      </ApplicationShell>

      {/* Onboarding Wizard Modal */}
      {isOnboardingOpen && (
        <OnboardingWizard
          onComplete={() => {
            setIsOnboardingOpen(false);
            loadEmployees();
          }}
          onDismiss={() => setIsOnboardingOpen(false)}
          activeOrgName={currentOrg?.organization_name || (isDemoMode ? 'Acme Global Dynamics' : undefined)}
        />
      )}

      {/* Create / Edit Employee Modal */}
      <CreateEmployeeModal
        isOpen={isCreateModalOpen}
        onClose={() => {
          setIsCreateModalOpen(false);
          setEmployeeToEdit(null);
        }}
        onSuccess={handleCreateSuccess}
        employeeToEdit={employeeToEdit}
      />

      {/* Employee Connector Permissions Modal */}
      {selectedEmployee && (
        <EmployeeConnectorModal
          employee={selectedEmployee}
          isOpen={isConnectorModalOpen}
          onClose={() => setIsConnectorModalOpen(false)}
        />
      )}

      {/* Authentication Modal */}
      <AuthModal
        isOpen={isAuthModalOpen}
        onClose={() => setIsAuthModalOpen(false)}
      />
    </>
  );
};

export const App: React.FC = () => {
  return (
    <AuthProvider>
      <MainAppContent />
    </AuthProvider>
  );
};

export default App;
