/**
 * Auth API service — wraps identity endpoints.
 */

import apiClient from "../api-client";
import type { LoginRequest, MeResponse, TokenResponse } from "./types";

export const authApi = {
  async login(credentials: LoginRequest): Promise<TokenResponse> {
    const { data } = await apiClient.post<TokenResponse>(
      "/api/v1/auth/login",
      credentials
    );
    return data;
  },

  async logout(): Promise<void> {
    await apiClient.post("/api/v1/auth/logout");
  },

  async me(): Promise<MeResponse> {
    const { data } = await apiClient.get<MeResponse>("/api/v1/auth/me");
    return data;
  },

  async refresh(refreshToken: string): Promise<TokenResponse> {
    const { data } = await apiClient.post<TokenResponse>(
      "/api/v1/auth/refresh",
      { refresh_token: refreshToken }
    );
    return data;
  },
};
