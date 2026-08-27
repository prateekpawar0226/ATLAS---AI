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
  LifeBuoy,
  Settings,
  ChevronLeft,
  ChevronRight,
  LogOut,
  Sparkles,
  Menu,
  X,
  Gauge,
  Activity,
} from 'lucide-react';
import { GlobalSearchModal } from './GlobalSearchModal';
import { NotificationCenter } from './NotificationCenter';
import { HelpCenter } from './HelpCenter';
import { SupportModal } from './SupportModal';
import { UserSettingsModal } from './UserSettingsModal';
import { DemoModeBanner } from './DemoModeBanner';
import { ProductTour } from './ProductTour';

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
        { key: 'plans', label: 'Plans & Quotas', icon: CreditCard },
        { key: 'security', label: 'Security & Posture', icon: Lock },
        { key: 'privacy', label: 'Privacy & Retention', icon: Database },
      ],
    },
    {
      label: 'Production & Readiness',
      items: [
        { key: 'readiness', label: 'Beta Readiness', icon: Gauge },
        { key: 'system', label: 'System Telemetry', icon: Activity },
      ],
    },
  ];

  return (
    <div className="min-h-screen bg-[#090D16] text-[#E2E8F0] flex flex-col font-sans antialiased">
      {/* Demo Mode Persistent Banner */}
      {isDemoMode && onExitDemo && <DemoModeBanner onExitDemo={onExitDemo} />}

      <div className="flex-1 flex overflow-hidden">
        {/* Desktop Sidebar Navigation */}
        <aside
          className={`hidden md:flex flex-col bg-[#0B1120] border-r border-slate-800 transition-all duration-200 z-30 ${
            isSidebarCollapsed ? 'w-16' : 'w-64'
          }`}
        >
          {/* Workspace Brand / Logo */}
          <div className="h-16 px-4 border-b border-slate-800 flex items-center justify-between">
            {!isSidebarCollapsed ? (
              <div className="flex items-center space-x-3 min-w-0">
                <div className="w-8 h-8 rounded-xl bg-gradient-to-tr from-indigo-600 via-blue-500 to-cyan-400 p-0.5 shadow-md shadow-indigo-500/20 shrink-0">
                  <div className="w-full h-full bg-[#0B1120] rounded-[10px] flex items-center justify-center">
                    <Bot className="w-4 h-4 text-cyan-400" />
                  </div>
                </div>
                <div className="min-w-0">
                  <div className="text-sm font-bold text-white tracking-tight truncate">ATLAS</div>
                  <div className="text-[10px] text-slate-400 truncate">
                    {activeOrg?.name || 'Workspace'}
                  </div>
                </div>
              </div>
            ) : (
              <div className="w-8 h-8 rounded-xl bg-gradient-to-tr from-indigo-600 to-cyan-400 p-0.5 mx-auto">
                <div className="w-full h-full bg-[#0B1120] rounded-[10px] flex items-center justify-center">
                  <Bot className="w-4 h-4 text-cyan-400" />
                </div>
              </div>
            )}

            <button
              onClick={() => setIsSidebarCollapsed(!isSidebarCollapsed)}
              className="text-slate-400 hover:text-white p-1 rounded-md hover:bg-slate-800 transition-colors"
              title={isSidebarCollapsed ? 'Expand Sidebar' : 'Collapse Sidebar'}
            >
              {isSidebarCollapsed ? <ChevronRight className="w-4 h-4" /> : <ChevronLeft className="w-4 h-4" />}
            </button>
          </div>

          {/* Navigation Groups */}
          <div className="flex-1 overflow-y-auto py-4 px-2 space-y-6">
            {navGroups.map((group, gIdx) => (
              <div key={gIdx} className="space-y-1">
                {!isSidebarCollapsed && (
                  <div className="px-3 text-[10px] font-bold text-slate-500 uppercase tracking-wider mb-2">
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
                      className={`w-full flex items-center space-x-3 px-3 py-2 rounded-xl text-xs font-semibold transition-all ${
                        isActive
                          ? 'bg-indigo-600/20 text-cyan-300 border border-indigo-500/40 shadow-sm'
                          : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900/60'
                      }`}
                    >
                      <Icon className={`w-4 h-4 shrink-0 ${isActive ? 'text-cyan-400' : 'text-slate-400'}`} />
                      {!isSidebarCollapsed && (
                        <span className="flex-1 text-left truncate">{item.label}</span>
                      )}
                      {!isSidebarCollapsed && item.badge && (
                        <span className="px-1.5 py-0.5 text-[10px] font-bold bg-amber-500 text-slate-950 rounded-full">
                          {item.badge}
                        </span>
                      )}
                    </button>
                  );
                })}
              </div>
            ))}
          </div>

          {/* Sidebar Footer Tour Trigger */}
          {!isSidebarCollapsed && (
            <div className="p-3 border-t border-slate-800/80 bg-slate-950/40">
              <button
                onClick={() => setIsTourOpen(true)}
                className="w-full px-3 py-2 text-xs font-medium text-slate-400 hover:text-cyan-300 bg-slate-900/60 hover:bg-slate-900 border border-slate-800 rounded-xl flex items-center space-x-2 transition-all"
              >
                <Sparkles className="w-3.5 h-3.5 text-cyan-400" />
                <span>Product Tour</span>
              </button>
            </div>
          )}
        </aside>

        {/* Main Workspace Area */}
        <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
          {/* Top Application Bar */}
          <header className="h-16 bg-[#0B1120]/80 backdrop-blur-md border-b border-slate-800 px-4 sm:px-6 flex items-center justify-between z-20">
            <div className="flex items-center space-x-3">
              <button
                onClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)}
                className="md:hidden text-slate-400 hover:text-white p-1 rounded-md"
              >
                {isMobileMenuOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
              </button>

              {/* Global Search Bar Button */}
              <button
                onClick={() => setIsSearchOpen(true)}
                className="w-48 sm:w-80 px-3.5 py-2 bg-slate-900/80 hover:bg-slate-900 border border-slate-800 hover:border-slate-700 rounded-xl text-xs text-slate-400 flex items-center justify-between transition-all"
              >
                <div className="flex items-center space-x-2 truncate">
                  <Search className="w-3.5 h-3.5 text-slate-400" />
                  <span className="truncate">Search employees, tasks, docs...</span>
                </div>
                <kbd className="hidden sm:inline-block px-1.5 py-0.5 text-[10px] font-mono bg-slate-800 border border-slate-700 rounded text-slate-400">
                  Ctrl K
                </kbd>
              </button>
            </div>

            {/* Right Header Actions */}
            <div className="flex items-center space-x-2 sm:space-x-3">
              {/* Notifications Center Button */}
              <button
                onClick={() => setIsNotificationsOpen(!isNotificationsOpen)}
                className="relative p-2 text-slate-400 hover:text-white hover:bg-slate-900 rounded-xl border border-transparent hover:border-slate-800 transition-all"
                title="Notifications"
              >
                <Bell className="w-4 h-4" />
                {unreadNotificationsCount > 0 && (
                  <span className="absolute top-1.5 right-1.5 w-2 h-2 bg-cyan-400 rounded-full animate-ping" />
                )}
                {unreadNotificationsCount > 0 && (
                  <span className="absolute top-1.5 right-1.5 w-2 h-2 bg-cyan-400 rounded-full" />
                )}
              </button>

              {/* Help Center Button */}
              <button
                onClick={() => setIsHelpOpen(true)}
                className="p-2 text-slate-400 hover:text-white hover:bg-slate-900 rounded-xl border border-transparent hover:border-slate-800 transition-all"
                title="Help & Guides"
              >
                <HelpCircle className="w-4 h-4" />
              </button>

              {/* Support Modal Button */}
              <button
                onClick={() => setIsSupportOpen(true)}
                className="p-2 text-slate-400 hover:text-white hover:bg-slate-900 rounded-xl border border-transparent hover:border-slate-800 transition-all"
                title="Support & Feedback"
              >
                <LifeBuoy className="w-4 h-4" />
              </button>

              {/* Settings Modal Button */}
              <button
                onClick={() => setIsSettingsOpen(true)}
                className="p-2 text-slate-400 hover:text-white hover:bg-slate-900 rounded-xl border border-transparent hover:border-slate-800 transition-all"
                title="Preferences"
              >
                <Settings className="w-4 h-4" />
              </button>

              <div className="h-6 w-px bg-slate-800 mx-1 hidden sm:block" />

              {/* User Profile / Logout */}
              <div className="flex items-center space-x-2">
                <div className="w-8 h-8 rounded-xl bg-indigo-600/20 border border-indigo-500/30 flex items-center justify-center text-cyan-400 font-bold text-xs">
                  {currentUser?.display_name ? currentUser.display_name[0].toUpperCase() : 'U'}
                </div>
                <div className="hidden lg:block text-left">
                  <div className="text-xs font-semibold text-white truncate max-w-[120px]">
                    {currentUser?.display_name || 'User'}
                  </div>
                  <div className="text-[10px] text-slate-400 truncate max-w-[120px]">
                    {currentUser?.email || ''}
                  </div>
                </div>

                {onLogout && (
                  <button
                    onClick={onLogout}
                    className="text-slate-400 hover:text-red-400 p-1.5 rounded-lg hover:bg-red-500/10 transition-colors"
                    title="Sign Out"
                  >
                    <LogOut className="w-4 h-4" />
                  </button>
                )}
              </div>
            </div>
          </header>

          {/* Main Dashboard Canvas Body */}
          <main className="flex-1 overflow-y-auto p-4 sm:p-6 lg:p-8 bg-[#090D16]">
            <div className="max-w-7xl mx-auto">{children}</div>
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
    </div>
  );
};
