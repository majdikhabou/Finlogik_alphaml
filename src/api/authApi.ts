import apiClient from "./client";

export interface UserProfile {
  id: number;
  username: string;
  email: string;
  created_at: string;
  updated_at: string;
}

export interface AuthTokenResponse {
  access_token: string;
  token_type: string;
}

export const authApi = {
  async register(username: string, email: string, password: string): Promise<UserProfile> {
    const res = await apiClient.post<UserProfile>("/auth/register", { username, email, password });
    return res.data;
  },

  async login(email: string, password: string): Promise<AuthTokenResponse> {
    const res = await apiClient.post<AuthTokenResponse>("/auth/login", { email, password });
    return res.data;
  },

  async getMe(): Promise<UserProfile> {
    const res = await apiClient.get<UserProfile>("/auth/me");
    return res.data;
  },

  async logout(): Promise<void> {
    await apiClient.post("/auth/logout");
  },

  async updateProfile(data: { username?: string; email?: string; password?: string }): Promise<UserProfile> {
    const res = await apiClient.put<UserProfile>("/users/me", data);
    return res.data;
  },

  async deleteAccount(): Promise<void> {
    await apiClient.delete("/users/me");
  }
};
