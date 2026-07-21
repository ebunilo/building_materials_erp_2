"use client";

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useState,
  type ReactNode,
} from "react";

import apiClient from "../api-client";
import { authApi } from "./api";
import { tokenStore } from "./token";
import type { AuthState, LoginRequest, MeResponse } from "./types";

interface AuthContextValue extends AuthState {
  login: (credentials: LoginRequest) => Promise<void>;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [state, setState] = useState<AuthState>({
    user: null,
    isAuthenticated: false,
    isLoading: true,
  });

  /** Sync the axios client header whenever the access token changes. */
  const syncHeader = useCallback((token: string | null) => {
    if (token) {
      apiClient.defaults.headers.common["Authorization"] = `Bearer ${token}`;
    } else {
      delete apiClient.defaults.headers.common["Authorization"];
    }
  }, []);

  /** Load the current user from the API using a stored token. */
  const loadUser = useCallback(async () => {
    const token = tokenStore.getAccess();
    if (!token) {
      setState({ user: null, isAuthenticated: false, isLoading: false });
      return;
    }
    syncHeader(token);
    try {
      const me: MeResponse = await authApi.me();
      setState({ user: me, isAuthenticated: true, isLoading: false });
    } catch {
      tokenStore.clear();
      syncHeader(null);
      setState({ user: null, isAuthenticated: false, isLoading: false });
    }
  }, [syncHeader]);

  useEffect(() => {
    loadUser();
  }, [loadUser]);

  const login = useCallback(
    async (credentials: LoginRequest) => {
      const response = await authApi.login(credentials);
      tokenStore.set(response.access_token, response.refresh_token);
      syncHeader(response.access_token);
      const me: MeResponse = await authApi.me();
      setState({ user: me, isAuthenticated: true, isLoading: false });
    },
    [syncHeader]
  );

  const logout = useCallback(async () => {
    try {
      await authApi.logout();
    } finally {
      tokenStore.clear();
      syncHeader(null);
      setState({ user: null, isAuthenticated: false, isLoading: false });
    }
  }, [syncHeader]);

  return (
    <AuthContext.Provider value={{ ...state, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuthContext(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuthContext must be used within AuthProvider");
  }
  return ctx;
}
