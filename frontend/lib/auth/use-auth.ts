"use client";

import { useRouter } from "next/navigation";
import { useCallback } from "react";
import { useAuthContext } from "./auth-context";
import type { LoginRequest } from "./types";

/**
 * useAuth — convenience hook for components.
 *
 * Provides: user, isAuthenticated, isLoading, login, logout
 */
export function useAuth() {
  const ctx = useAuthContext();
  const router = useRouter();

  const login = useCallback(
    async (credentials: LoginRequest) => {
      await ctx.login(credentials);
      router.push("/dashboard");
    },
    [ctx, router]
  );

  const logout = useCallback(async () => {
    await ctx.logout();
    router.push("/login");
  }, [ctx, router]);

  return {
    user: ctx.user,
    isAuthenticated: ctx.isAuthenticated,
    isLoading: ctx.isLoading,
    login,
    logout,
  };
}
