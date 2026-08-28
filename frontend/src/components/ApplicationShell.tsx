import React, { useState, useEffect } from 'react';
import {
  Bot,
  ListTodo,
  BookOpen,
  Plug,
  BarChart3,
  Shield,
  FileText,
  Building2,
  CreditCard,
  Lock,
  Database,
  Search,
  Bell,
  HelpCircle,
  Settings,
  ChevronLeft,
  ChevronRight,
  LogOut,
  Sparkles,
  Menu,
  X,
  Gauge,
  Activity,
  Cpu,
  Workflow,
  Clock,
  MessageSquare,
  FlaskConical,
} from 'lucide-react';
import { GlobalSearchModal } from './GlobalSearchModal';
import { NotificationCenter } from './NotificationCenter';
import { HelpCenter } from './HelpCenter';
import { SupportModal } from './SupportModal';
import { UserSettingsModal } from './UserSettingsModal';
import { DemoModeBanner } from './DemoModeBanner';
import { ProductTour } from './ProductTour';
import { GatewaySettingsModal } from './GatewaySettingsModal';
import { EnterpriseChatBridgeModal } from './EnterpriseChatBridgeModal';

interface ApplicationShellProps {
  activeTab: string;
  onTabChange: (tab: string) => void;
  children: React.ReactNode;
  currentUser?: any;
  activeOrg?: any;
  isDemoMode?: boolean;
  onExitDemo?: () => void;
  onLogout?: () => void;
  unreadNotificationsCount?: number;
  pendingApprovalsCount?: number;
}

export const ApplicationShell: React.FC<ApplicationShellProps> = ({
  activeTab,
  onTabChange,
  children,
  currentUser,
  activeOrg,
  isDemoMode = false,
  onExitDemo,
  onLogout,
  unreadNotificationsCount = 0,
  pendingApprovalsCount = 0,
}) => {
  const [isSidebarCollapsed, setIsSidebarCollapsed] = useState(false);
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);
  const [isSearchOpen, setIsSearchOpen] = useState(false);
  const [isNotificationsOpen, setIsNotificationsOpen] = useState(false);
  const [isHelpOpen, setIsHelpOpen] = useState(false);
  const [isSupportOpen, setIsSupportOpen] = useState(false);
  const [isSettingsOpen, setIsSettingsOpen] = useState(false);
  const [isTourOpen, setIsTourOpen] = useState(false);
  const [isGatewaySettingsOpen, setIsGatewaySettingsOpen] = useState(false);
  const [isChatBridgeOpen, setIsChatBridgeOpen] = useState(false);

  // Global Ctrl+K keyboard shortcut listener
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        setIsSearchOpen(true);
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, []);

  const navGroups = [
    {
      label: 'Core Workspace',
      items: [
        { key: 'employees', label: 'AI Employees', icon: Bot },
        {
          key: 'tasks',
          label: 'Tasks & Governance',
          icon: ListTodo,
          badge: pendingApprovalsCount > 0 ? `${pendingApprovalsCount}` : undefined,
        },
        { key: 'workflows', label: 'Visual Workflows', icon: Workflow, badge: 'NEW' },
        { key: 'schedules', label: 'Autonomous Schedules', icon: Clock },
        { key: 'knowledge', label: 'Company Knowledge', icon: BookOpen },
        { key: 'connectors', label: 'Enterprise Connectors', icon: Plug },
      ],
    },
    {
      label: 'Intelligence & Safety',
      items: [
        { key: 'analytics', label: 'Insights & Analytics', icon: BarChart3 },
        { key: 'safety', label: 'Safety & Guardrails', icon: Shield },
        { key: 'audit', label: 'Operational Audit', icon: FileText },
      ],
    },
    {
      label: 'Organization & Compliance',
      items: [
        { key: 'organization', label: 'Team & Members', icon: Building2 },
        ...(!isDemoMode ? [{ key: 'plans', label: 'Plans & Quotas', icon: CreditCard }] : []),
        { key: 'security', label: 'Security & Posture', icon: Lock },
        { key: 'privacy', label: 'Privacy & Retention', icon: Database },
      ],
    },
    ...(!isDemoMode
      ? [
          {
            label: 'Production & Admin Lab',
            items: [
              { key: 'admin_test', label: 'Admin & Test Studio', icon: FlaskConical, badge: 'TEST' },
              { key: 'readiness', label: 'Beta Readiness', icon: Gauge },
              { key: 'system', label: 'System Telemetry', icon: Activity },
            ],
          },
        ]
      : [
          {
            label: 'Admin & Diagnostics',
            items: [
              { key: 'admin_test', label: 'Admin & Test Studio', icon: FlaskConical, badge: 'TEST' },
            ],
          },
        ]),
  ];

  return (
    <div style={{ minHeight: '100vh', background: '#f8fafd', color: '#202124', display: 'flex', flexDirection: 'column', fontFamily: 'var(--font-sans)' }}>
      {/* Demo Mode Persistent Banner */}
      {isDemoMode && onExitDemo && <DemoModeBanner onExitDemo={onExitDemo} />}

      <div style={{ flex: 1, display: 'flex', overflow: 'hidden' }}>
        {/* Desktop Google-Style Sidebar Navigation */}
        <aside
          style={{
            width: isSidebarCollapsed ? '72px' : '260px',
            background: '#ffffff',
            borderRight: '1px solid #e0e3e7',
            display: 'flex',
            flexDirection: 'column',
            transition: 'width 0.2s cubic-bezier(0.16, 1, 0.3, 1)',
            zIndex: 30,
            boxShadow: '0 1px 3px 0 rgba(60,64,67,0.06)',
          }}
        >
          {/* Workspace Brand Header */}
          <div style={{ height: '64px', padding: '0 1rem', borderBottom: '1px solid #e0e3e7', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            {!isSidebarCollapsed ? (
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', minWidth: 0 }}>
                <div style={{
                  width: '34px',
                  height: '34px',
                  borderRadius: '8px',
                  background: 'linear-gradient(135deg, #1a73e8 0%, #34a853 50%, #fbbc04 100%)',
                  padding: '2px',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  flexShrink: 0,
                }}>
                  <div style={{ width: '100%', height: '100%', background: '#ffffff', borderRadius: '6px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                    <Bot size={18} color="#1a73e8" />
                  </div>
                </div>
                <div style={{ minWidth: 0 }}>
                  <div style={{ fontSize: '0.92rem', fontWeight: 800, color: '#202124', letterSpacing: '-0.02em', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                    ATLAS OS
                  </div>
                  <div style={{ fontSize: '0.7rem', color: '#5f6368', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                    {activeOrg?.name || 'Enterprise'}
                  </div>
                </div>
              </div>
            ) : (
              <div style={{
                width: '32px',
                height: '32px',
                borderRadius: '8px',
                background: 'linear-gradient(135deg, #1a73e8, #34a853)',
                padding: '2px',
                margin: '0 auto',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}>
                <div style={{ width: '100%', height: '100%', background: '#ffffff', borderRadius: '6px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                  <Bot size={16} color="#1a73e8" />
                </div>
              </div>
            )}

            <button
              onClick={() => setIsSidebarCollapsed(!isSidebarCollapsed)}
              style={{
                background: 'none',
                border: 'none',
                cursor: 'pointer',
                color: '#5f6368',
                padding: '4px',
                borderRadius: '6px',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}
              title={isSidebarCollapsed ? 'Expand Sidebar' : 'Collapse Sidebar'}
            >
              {isSidebarCollapsed ? <ChevronRight size={16} /> : <ChevronLeft size={16} />}
            </button>
          </div>

          {/* Navigation Groups */}
          <div style={{ flex: 1, overflowY: 'auto', padding: '1rem 0.5rem', display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
            {navGroups.map((group, gIdx) => (
              <div key={gIdx} style={{ display: 'flex', flexDirection: 'column', gap: '0.2rem' }}>
                {!isSidebarCollapsed && (
                  <div style={{ padding: '0 0.75rem', fontSize: '0.68rem', fontWeight: 700, color: '#80868b', textTransform: 'uppercase', letterSpacing: '0.08em', marginBottom: '0.35rem' }}>
                    {group.label}
                  </div>
                )}
                {group.items.map((item) => {
                  const Icon = item.icon;
                  const isActive = activeTab === item.key;
                  return (
                    <button
                      key={item.key}
                      onClick={() => onTabChange(item.key)}
                      title={isSidebarCollapsed ? item.label : undefined}
                      style={{
                        width: '100%',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '0.75rem',
                        padding: isSidebarCollapsed ? '0.6rem 0' : '0.55rem 0.85rem',
                        justifyContent: isSidebarCollapsed ? 'center' : 'flex-start',
                        borderRadius: '9999px',
                        border: 'none',
                        fontSize: '0.82rem',
                        fontWeight: isActive ? 700 : 500,
                        cursor: 'pointer',
                        background: isActive ? '#e8f0fe' : 'transparent',
                        color: isActive ? '#1967d2' : '#3c4043',
                        transition: 'all 0.15s ease',
                      }}
                    >
                      <Icon size={18} color={isActive ? '#1a73e8' : '#5f6368'} style={{ flexShrink: 0 }} />
                      {!isSidebarCollapsed && (
                        <span style={{ flex: 1, textAlign: 'left', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                          {item.label}
                        </span>
                      )}
                      {!isSidebarCollapsed && item.badge && (
                        <span style={{ padding: '0.1rem 0.45rem', fontSize: '0.68rem', fontWeight: 700, background: '#fbbc04', color: '#202124', borderRadius: '999px' }}>
                          {item.badge}
                        </span>
                      )}
                    </button>
                  );
                })}
              </div>
            ))}
          </div>

          {/* Sidebar Footer AI Gateway Key & Tour */}
          {!isSidebarCollapsed && (
            <div style={{ padding: '0.75rem', borderTop: '1px solid #e0e3e7', background: '#f8fafd', display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
              <button
                onClick={() => setIsGatewaySettingsOpen(true)}
                style={{
                  width: '100%',
                  padding: '0.45rem 0.75rem',
                  fontSize: '0.75rem',
                  fontWeight: 600,
                  color: '#1a73e8',
                  background: '#ffffff',
                  border: '1px solid #d2e3fc',
                  borderRadius: '8px',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.45rem',
                  cursor: 'pointer',
                }}
              >
                <Cpu size={14} color="#1a73e8" />
                <span>AI Gateway Keys</span>
              </button>

              <button
                onClick={() => setIsTourOpen(true)}
                style={{
                  width: '100%',
                  padding: '0.45rem 0.75rem',
                  fontSize: '0.75rem',
                  fontWeight: 600,
                  color: '#5f6368',
                  background: '#ffffff',
                  border: '1px solid #e0e3e7',
                  borderRadius: '8px',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.45rem',
                  cursor: 'pointer',
                }}
              >
                <Sparkles size={14} color="#fbbc04" />
                <span>Product Tour</span>
              </button>
            </div>
          )}
        </aside>

        {/* Main Workspace Area */}
        <div style={{ flex: 1, display: 'flex', flexDirection: 'column', minWidth: 0, overflow: 'hidden' }}>
          {/* Top Application Bar (Google Cloud / Workspace Design) */}
          <header style={{
            height: '64px',
            background: '#ffffff',
            borderBottom: '1px solid #e0e3e7',
            padding: '0 1.25rem',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            boxShadow: '0 1px 2px 0 rgba(60,64,67,0.06)',
            zIndex: 20,
          }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
              <button
                onClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)}
                style={{ display: 'none', background: 'none', border: 'none', cursor: 'pointer', color: '#5f6368' }}
                className="mobile-menu-btn"
              >
                {isMobileMenuOpen ? <X size={20} /> : <Menu size={20} />}
              </button>

              {/* Global Search Bar (Google Pill Style) */}
              <button
                onClick={() => setIsSearchOpen(true)}
                style={{
                  width: '320px',
                  padding: '0.5rem 0.85rem',
                  background: '#f1f3f4',
                  border: '1px solid transparent',
                  borderRadius: '9999px',
                  fontSize: '0.8rem',
                  color: '#5f6368',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  cursor: 'pointer',
                  transition: 'all 0.2s ease',
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                  <Search size={15} color="#5f6368" />
                  <span>Search employees, tasks, docs...</span>
                </div>
                <kbd style={{ padding: '0.1rem 0.4rem', fontSize: '0.68rem', fontFamily: 'var(--font-mono)', background: '#ffffff', border: '1px solid #dadce0', borderRadius: '4px', color: '#5f6368' }}>
                  Ctrl K
                </kbd>
              </button>
            </div>

            {/* Right Header Actions */}
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem' }}>
              {/* AI Gateway Quick Pill (Owner-Only) */}
              {!isDemoMode && (currentUser?.role === 'OWNER' || currentUser?.email === 'admin@atlas.local' || currentUser?.email === 'prateek@atlas(owner).com' || currentUser?.email === 'prateek@atlas.com') && (
                <button
                  onClick={() => setIsGatewaySettingsOpen(true)}
                  title="AI Gateway Multi-Key Vault (Owner Only)"
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.35rem',
                    padding: '0.35rem 0.75rem',
                    borderRadius: '9999px',
                    background: '#e8f0fe',
                    border: '1px solid #1a73e8',
                    cursor: 'pointer',
                    transition: 'all 0.2s ease',
                  }}
                >
                  <Cpu size={14} color="#1a73e8" />
                  <span style={{ fontSize: '0.75rem', fontWeight: 700, color: '#1a73e8' }}>
                    AI Gateway
                  </span>
                </button>
              )}

              {/* Slack & Teams Chat Bridge Button */}
              <button
                onClick={() => setIsChatBridgeOpen(true)}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.35rem',
                  padding: '0.35rem 0.75rem',
                  borderRadius: '9999px',
                  background: '#f3e8fd',
                  border: '1px solid #e9d5ff',
                  color: '#6b21a8',
                  fontSize: '0.74rem',
                  fontWeight: 600,
                  cursor: 'pointer',
                  transition: 'all 0.2s ease',
                }}
                title="Open Slack / Teams Live Agent Chat Bridge"
              >
                <MessageSquare size={13} color="#6b21a8" />
                <span>Slack & Teams</span>
              </button>

              {/* Notifications Center Button */}
              <button
                onClick={() => setIsNotificationsOpen(!isNotificationsOpen)}
                style={{
                  position: 'relative',
                  padding: '0.45rem',
                  background: '#f8fafd',
                  border: '1px solid #e0e3e7',
                  borderRadius: '8px',
                  cursor: 'pointer',
                  color: '#5f6368',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                }}
                title="Notifications"
              >
                <Bell size={16} />
                {unreadNotificationsCount > 0 && (
                  <span style={{ position: 'absolute', top: '4px', right: '4px', width: '8px', height: '8px', background: '#ea4335', borderRadius: '50%' }} />
                )}
              </button>

              {/* Help Center Button */}
              <button
                onClick={() => setIsHelpOpen(true)}
                style={{
                  padding: '0.45rem',
                  background: '#f8fafd',
                  border: '1px solid #e0e3e7',
                  borderRadius: '8px',
                  cursor: 'pointer',
                  color: '#5f6368',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                }}
                title="Help & Documentation"
              >
                <HelpCircle size={16} />
              </button>

              {/* Settings Modal Button */}
              <button
                onClick={() => setIsSettingsOpen(true)}
                style={{
                  padding: '0.45rem',
                  background: '#f8fafd',
                  border: '1px solid #e0e3e7',
                  borderRadius: '8px',
                  cursor: 'pointer',
                  color: '#5f6368',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                }}
                title="Preferences"
              >
                <Settings size={16} />
              </button>

              <div style={{ width: '1px', height: '24px', background: '#e0e3e7', margin: '0 0.25rem' }} />

              {/* User Profile Chip */}
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', padding: '0.25rem 0.5rem', borderRadius: '9999px', background: '#f8fafd', border: '1px solid #e0e3e7' }}>
                <div style={{ width: '28px', height: '28px', borderRadius: '50%', background: '#1a73e8', color: '#ffffff', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.75rem', fontWeight: 700 }}>
                  {currentUser?.display_name ? currentUser.display_name[0].toUpperCase() : 'A'}
                </div>
                <div style={{ textAlign: 'left', lineHeight: 1.2 }}>
                  <div style={{ fontSize: '0.75rem', fontWeight: 700, color: '#202124', maxWidth: '120px', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                    {currentUser?.display_name || 'Admin Owner'}
                  </div>
                  <div style={{ fontSize: '0.65rem', color: '#5f6368' }}>
                    {isDemoMode ? 'Demo Mode' : 'Owner'}
                  </div>
                </div>

                {onLogout && (
                  <button
                    onClick={onLogout}
                    style={{ background: 'none', border: 'none', cursor: 'pointer', color: '#5f6368', padding: '2px 4px', display: 'flex', alignItems: 'center' }}
                    title="Sign Out"
                  >
                    <LogOut size={14} />
                  </button>
                )}
              </div>
            </div>
          </header>

          {/* Main Dashboard Canvas */}
          <main style={{ flex: 1, overflowY: 'auto', background: '#f8fafd', padding: '1.25rem' }}>
            <div style={{ maxWidth: '1440px', margin: '0 auto' }}>{children}</div>
          </main>
        </div>
      </div>

      {/* Global Search Dialog */}
      <GlobalSearchModal
        isOpen={isSearchOpen}
        onClose={() => setIsSearchOpen(false)}
        onNavigate={(type) => {
          if (type === 'EMPLOYEE') onTabChange('employees');
          else if (type === 'TASK') onTabChange('tasks');
          else if (type === 'DOCUMENT') onTabChange('knowledge');
          else if (type === 'CONNECTOR') onTabChange('connectors');
          else if (type === 'INSIGHT') onTabChange('analytics');
        }}
      />

      {/* Notifications Popover */}
      <NotificationCenter
        isOpen={isNotificationsOpen}
        onClose={() => setIsNotificationsOpen(false)}
        onNavigate={(link) => {
          if (link.includes('tasks')) onTabChange('tasks');
          else if (link.includes('security')) onTabChange('security');
          else if (link.includes('connectors')) onTabChange('connectors');
          setIsNotificationsOpen(false);
        }}
      />

      {/* Help & Guides Modal */}
      <HelpCenter
        isOpen={isHelpOpen}
        onClose={() => setIsHelpOpen(false)}
        onOpenSupport={() => setIsSupportOpen(true)}
      />

      {/* Support & Feedback Modal */}
      <SupportModal
        isOpen={isSupportOpen}
        onClose={() => setIsSupportOpen(false)}
      />

      {/* User Preferences Modal */}
      <UserSettingsModal
        isOpen={isSettingsOpen}
        onClose={() => setIsSettingsOpen(false)}
      />

      {/* Interactive Spotlight Product Tour */}
      <ProductTour
        isOpen={isTourOpen}
        onClose={() => setIsTourOpen(false)}
        onNavigateTab={(tab) => onTabChange(tab)}
      />

      {/* In-App AI Gateway & Key Manager Modal */}
      <GatewaySettingsModal
        isOpen={isGatewaySettingsOpen}
        onClose={() => setIsGatewaySettingsOpen(false)}
      />

      {/* Slack & Microsoft Teams Channel Bridge Modal */}
      <EnterpriseChatBridgeModal
        isOpen={isChatBridgeOpen}
        onClose={() => setIsChatBridgeOpen(false)}
      />
    </div>
  );
};
