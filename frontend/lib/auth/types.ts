/** Auth-related TypeScript types for the ERP identity module. */

export interface UserOut {
  id: string;
  email: string;
  username: string | null;
  user_type: string;
  status: string;
  last_login_at: string | null;
  created_at: string;
  updated_at: string;
}

export interface MeResponse {
  id: string;
  email: string;
  username: string | null;
  user_type: string;
  status: string;
  roles: string[];
  permissions: string[];
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  user: UserOut;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface AuthState {
  user: MeResponse | null;
  isAuthenticated: boolean;
  isLoading: boolean;
}
