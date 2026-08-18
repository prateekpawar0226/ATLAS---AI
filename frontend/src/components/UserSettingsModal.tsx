import React, { useState, useEffect } from 'react';
import {
  Settings,
  Moon,
  Sun,
  Eye,
  Bell,
  Check,
  X,
  Sliders,
} from 'lucide-react';
import { getUserPreferences, updateUserPreferences } from '../services/api';

interface UserSettingsModalProps {
  isOpen: boolean;
  onClose: () => void;
}

export const UserSettingsModal: React.FC<UserSettingsModalProps> = ({
  isOpen,
  onClose,
}) => {
  const [theme, setTheme] = useState<'dark' | 'light' | 'system'>('dark');
  const [reducedMotion, setReducedMotion] = useState(false);
  const [timezone, setTimezone] = useState('UTC');
  const [notificationsEnabled, setNotificationsEnabled] = useState(true);
  const [isSaving, setIsSaving] = useState(false);
  const [saveSuccess, setSaveSuccess] = useState(false);

  useEffect(() => {
    if (isOpen) {
      loadPreferences();
    }
  }, [isOpen]);

  const loadPreferences = async () => {
    try {
      const prefs = await getUserPreferences();
      if (prefs) {
        if (prefs.theme) setTheme(prefs.theme);
        if (prefs.reduced_motion !== undefined) setReducedMotion(prefs.reduced_motion);
        if (prefs.timezone) setTimezone(prefs.timezone);
        if (prefs.notifications_enabled !== undefined) setNotificationsEnabled(prefs.notifications_enabled);
      }
    } catch (err) {
      console.warn('Could not load user preferences:', err);
    }
  };

  const handleSave = async () => {
    setIsSaving(true);
    setSaveSuccess(false);
    try {
      await updateUserPreferences({
        theme,
        reduced_motion: reducedMotion,
        timezone,
        notifications_enabled: notificationsEnabled,
      });

      // Apply reduced motion class to document body if selected
      if (reducedMotion) {
        document.documentElement.classList.add('reduce-motion');
      } else {
        document.documentElement.classList.remove('reduce-motion');
      }

      setSaveSuccess(true);
      setTimeout(() => {
        setSaveSuccess(false);
        onClose();
      }, 600);
    } catch (err) {
      console.error('Error saving user preferences:', err);
    } finally {
      setIsSaving(false);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 bg-black/75 backdrop-blur-sm flex items-center justify-center p-4">
      <div className="bg-[#0B1120] border border-slate-700/80 rounded-2xl w-full max-w-md shadow-2xl overflow-hidden flex flex-col animate-in fade-in zoom-in-95 duration-150">
        {/* Header */}
        <div className="px-6 py-4 bg-slate-900/80 border-b border-slate-800 flex items-center justify-between">
          <div className="flex items-center space-x-2.5">
            <div className="w-8 h-8 rounded-lg bg-indigo-600/20 border border-indigo-500/30 flex items-center justify-center text-cyan-400">
              <Sliders className="w-4 h-4" />
            </div>
            <div>
              <h3 className="text-sm font-bold text-white">User Preferences</h3>
              <p className="text-[11px] text-slate-400">Display, Accessibility, and Notifications</p>
            </div>
          </div>

          <button onClick={onClose} className="text-slate-400 hover:text-white p-1 rounded-md">
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Body Form */}
        <div className="p-6 space-y-5">
          {/* Theme Option */}
          <div>
            <label className="text-xs font-semibold text-slate-300 block mb-2">Interface Theme</label>
            <div className="grid grid-cols-3 gap-2">
              {[
                { key: 'dark', label: 'Dark Mode', icon: Moon },
                { key: 'light', label: 'Light Mode', icon: Sun },
                { key: 'system', label: 'System', icon: Settings },
              ].map((t) => {
                const Icon = t.icon;
                return (
                  <button
                    key={t.key}
                    type="button"
                    onClick={() => setTheme(t.key as any)}
                    className={`p-2.5 rounded-xl border text-xs font-medium flex flex-col items-center justify-center space-y-1.5 transition-all ${
                      theme === t.key
                        ? 'bg-indigo-950/60 border-indigo-500 text-white'
                        : 'bg-slate-900/40 border-slate-800 text-slate-400 hover:bg-slate-800/40'
                    }`}
                  >
                    <Icon className="w-4 h-4 text-cyan-400" />
                    <span>{t.label}</span>
                  </button>
                );
              })}
            </div>
          </div>

          {/* Reduced Motion Toggle */}
          <div className="p-3.5 bg-slate-900/60 border border-slate-800 rounded-xl flex items-center justify-between">
            <div className="pr-4">
              <div className="text-xs font-semibold text-white flex items-center space-x-1.5">
                <Eye className="w-3.5 h-3.5 text-indigo-400" />
                <span>Reduced Motion</span>
              </div>
              <p className="text-[11px] text-slate-400 mt-0.5">
                Minimizes 3D particle animations and UI transitions for accessibility.
              </p>
            </div>
            <input
              type="checkbox"
              checked={reducedMotion}
              onChange={(e) => setReducedMotion(e.target.checked)}
              className="w-4 h-4 accent-indigo-500 rounded cursor-pointer"
            />
          </div>

          {/* Timezone Selection */}
          <div>
            <label className="text-xs font-semibold text-slate-300 block mb-1">Timezone</label>
            <select
              value={timezone}
              onChange={(e) => setTimezone(e.target.value)}
              className="w-full px-3 py-2 bg-slate-900 border border-slate-700 rounded-lg text-xs text-white focus:outline-none focus:border-indigo-500"
            >
              <option value="UTC">UTC (Universal Coordinated Time)</option>
              <option value="America/New_York">America / New York (EST/EDT)</option>
              <option value="America/Los_Angeles">America / Los Angeles (PST/PDT)</option>
              <option value="Europe/London">Europe / London (GMT/BST)</option>
              <option value="Asia/Tokyo">Asia / Tokyo (JST)</option>
              <option value="Asia/Kolkata">Asia / Kolkata (IST)</option>
            </select>
          </div>

          {/* Notifications Toggle */}
          <div className="p-3.5 bg-slate-900/60 border border-slate-800 rounded-xl flex items-center justify-between">
            <div>
              <div className="text-xs font-semibold text-white flex items-center space-x-1.5">
                <Bell className="w-3.5 h-3.5 text-cyan-400" />
                <span>In-App Notifications</span>
              </div>
              <p className="text-[11px] text-slate-400 mt-0.5">
                Receive real-time alerts for task approvals and completions.
              </p>
            </div>
            <input
              type="checkbox"
              checked={notificationsEnabled}
              onChange={(e) => setNotificationsEnabled(e.target.checked)}
              className="w-4 h-4 accent-indigo-500 rounded cursor-pointer"
            />
          </div>
        </div>

        {/* Footer Controls */}
        <div className="px-6 py-4 bg-slate-900/80 border-t border-slate-800 flex items-center justify-between">
          {saveSuccess ? (
            <div className="text-xs text-emerald-400 font-semibold flex items-center space-x-1.5">
              <Check className="w-4 h-4" />
              <span>Preferences Saved</span>
            </div>
          ) : <div />}

          <div className="flex items-center space-x-3">
            <button
              onClick={onClose}
              className="px-3.5 py-2 text-xs font-semibold text-slate-400 hover:text-white transition-colors"
            >
              Cancel
            </button>
            <button
              onClick={handleSave}
              disabled={isSaving}
              className="px-5 py-2 bg-indigo-600 hover:bg-indigo-500 text-xs font-bold text-white rounded-lg transition-all disabled:opacity-50"
            >
              {isSaving ? 'Saving...' : 'Save Preferences'}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
