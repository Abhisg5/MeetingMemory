import { api, apiClient } from './api';
import { User } from '../types';

export interface LoginCredentials {
  username: string; // OAuth2PasswordRequestForm uses 'username' field
  password: string;
}

export interface RegisterData {
  email: string;
  password: string;
  full_name: string;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export const authService = {
  async login(credentials: LoginCredentials): Promise<TokenResponse> {
    const formData = new FormData();
    formData.append('username', credentials.username);
    formData.append('password', credentials.password);

    const response = await api.post('/auth/login', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });

    const tokens = response.data;
    apiClient.setTokens(tokens.access_token, tokens.refresh_token);
    return tokens;
  },

  async register(data: RegisterData): Promise<User> {
    const response = await api.post('/auth/register', data);
    return response.data;
  },

  async getCurrentUser(): Promise<User> {
    const response = await api.get('/auth/me');
    return response.data;
  },

  async refreshToken(refreshToken: string): Promise<TokenResponse> {
    const response = await api.post('/auth/refresh', {
      refresh_token: refreshToken,
    });

    const tokens = response.data;
    apiClient.setTokens(tokens.access_token, tokens.refresh_token);
    return tokens;
  },

  logout() {
    apiClient.logout();
  },
};

