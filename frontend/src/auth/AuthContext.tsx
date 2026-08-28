import React, { createContext, useContext, useState, useEffect } from 'react';
import { UserProfile, OrganizationMembershipSummary, AuthTokens } from '../types';
import {
  apiService,
  setAuthSession,
  getAuthToken,
  getActiveOrgId,
} from '../services/api';

interface AuthContextType {
  user: UserProfile | null;
  currentOrg: OrganizationMembershipSummary | null;
  organizations: OrganizationMembershipSummary[];
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (email: string, password: string, twoFactorCode?: string, twoFactorToken?: string) => Promise<AuthTokens>;
  loginAsGuest: () => Promise<void>;
  register: (email: string, password: string, displayName: string, orgName?: string) => Promise<void>;
  logout: () => Promise<void>;
  switchOrganization: (orgId: string) => void;
  refreshProfile: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<UserProfile | null>(null);
  const [currentOrg, setCurrentOrg] = useState<OrganizationMembershipSummary | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);

  const loadUserProfile = async () => {
    try {
      const token = getAuthToken();
      if (!token) {
        setIsLoading(false);
        return;
      }
      const profile = await apiService.getCurrentUser();
      setUser(profile);

      const savedOrgId = getActiveOrgId();
      const matchedOrg = profile.organizations.find((o) => o.organization_id === savedOrgId);
      const active = matchedOrg || profile.organizations[0] || null;

      setCurrentOrg(active);
      if (active) {
        setAuthSession(token, active.organization_id);
      }
    } catch (err) {
      console.warn('Failed to restore user session:', err);
      // Try refresh token if available
      const refreshToken = localStorage.getItem('atlas_refresh_token');
      if (refreshToken) {
        try {
          const newTokens = await apiService.refreshSession(refreshToken);
          localStorage.setItem('atlas_refresh_token', newTokens.refresh_token);
          setAuthSession(newTokens.access_token, newTokens.organization_id);
          const profile = await apiService.getCurrentUser();
          setUser(profile);
          setCurrentOrg(profile.organizations[0] || null);
        } catch {
          setAuthSession(null, null);
          localStorage.removeItem('atlas_refresh_token');
          setUser(null);
          setCurrentOrg(null);
        }
      } else {
        setAuthSession(null, null);
        setUser(null);
        setCurrentOrg(null);
      }
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadUserProfile();
  }, []);

  const login = async (email: string, password: string, twoFactorCode?: string, twoFactorToken?: string): Promise<AuthTokens> => {
    setIsLoading(true);
    try {
      const tokens = await apiService.login({
        email,
        password,
        two_factor_code: twoFactorCode,
        two_factor_token: twoFactorToken,
      });

      // If 2FA challenge is requested, return without setting active session
      if (tokens.requires_2fa) {
        return tokens;
      }

      localStorage.setItem('atlas_refresh_token', tokens.refresh_token);
      setAuthSession(tokens.access_token, tokens.organization_id);

      const profile = await apiService.getCurrentUser();
      setUser(profile);

      const active = profile.organizations.find((o) => o.organization_id === tokens.organization_id) || profile.organizations[0] || null;
      setCurrentOrg(active);
      if (active) {
        setAuthSession(tokens.access_token, active.organization_id);
      }
      return tokens;
    } finally {
      setIsLoading(false);
    }
  };

  const loginAsGuest = async () => {
    setIsLoading(true);
    try {
      const tokens = await apiService.guestLogin();
      localStorage.setItem('atlas_refresh_token', tokens.refresh_token);
      setAuthSession(tokens.access_token, tokens.organization_id);

      const profile = await apiService.getCurrentUser();
      setUser(profile);

      const active = profile.organizations.find((o) => o.organization_id === tokens.organization_id) || profile.organizations[0] || null;
      setCurrentOrg(active);
      if (active) {
        setAuthSession(tokens.access_token, active.organization_id);
      }
    } finally {
      setIsLoading(false);
    }
  };

  const register = async (email: string, password: string, displayName: string, orgName?: string) => {
    setIsLoading(true);
    try {
      const tokens = await apiService.register({
        email,
        password,
        display_name: displayName,
        organization_name: orgName,
      });
      localStorage.setItem('atlas_refresh_token', tokens.refresh_token);
      setAuthSession(tokens.access_token, tokens.organization_id);

      const profile = await apiService.getCurrentUser();
      setUser(profile);

      const active = profile.organizations.find((o) => o.organization_id === tokens.organization_id) || profile.organizations[0] || null;
      setCurrentOrg(active);
      if (active) {
        setAuthSession(tokens.access_token, active.organization_id);
      }
    } finally {
      setIsLoading(false);
    }
  };

  const logout = async () => {
    const refreshToken = localStorage.getItem('atlas_refresh_token');
    if (refreshToken) {
      try {
        await apiService.logout(refreshToken);
      } catch (err) {
        console.warn('Logout API notification failed:', err);
      }
    }
    localStorage.removeItem('atlas_refresh_token');
    setAuthSession(null, null);
    setUser(null);
    setCurrentOrg(null);
  };

  const switchOrganization = (orgId: string) => {
    if (!user) return;
    const target = user.organizations.find((o) => o.organization_id === orgId);
    if (target) {
      setCurrentOrg(target);
      setAuthSession(getAuthToken(), target.organization_id);
      window.location.reload(); // Reload to refresh all active scopes cleanly
    }
  };

  const refreshProfile = async () => {
    if (getAuthToken()) {
      await loadUserProfile();
    }
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        currentOrg,
        organizations: user?.organizations || [],
        isAuthenticated: !!user,
        isLoading,
        login,
        loginAsGuest,
        register,
        logout,
        switchOrganization,
        refreshProfile,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = (): AuthContextType => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};
