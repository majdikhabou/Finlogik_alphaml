/**
 * Axios-compatible API client for React frontend -> FastAPI communication with JWT Bearer token support.
 */

const BASE_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000/api";

export interface ApiResponse<T> {
  data: T;
  status: number;
  statusText: string;
}

function getAuthHeaders(): Record<string, string> {
  const token = localStorage.getItem("alphaml_token");
  if (token) {
    return { Authorization: `Bearer ${token}` };
  }
  return {};
}

export const apiClient = {
  async get<T = any>(url: string, config?: RequestInit): Promise<ApiResponse<T>> {
    const fullUrl = url.startsWith("http") ? url : `${BASE_URL}${url}`;
    const res = await fetch(fullUrl, {
      method: "GET",
      headers: {
        "Content-Type": "application/json",
        ...getAuthHeaders(),
        ...(config?.headers || {}),
      },
      ...config,
    });
    if (!res.ok) {
      const errBody = await res.json().catch(() => ({}));
      throw new Error(errBody.detail || `HTTP ${res.status}: ${res.statusText}`);
    }
    const data = await res.json();
    return { data, status: res.status, statusText: res.statusText };
  },

  async post<T = any>(url: string, body?: any, config?: RequestInit): Promise<ApiResponse<T>> {
    const fullUrl = url.startsWith("http") ? url : `${BASE_URL}${url}`;
    const res = await fetch(fullUrl, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        ...getAuthHeaders(),
        ...(config?.headers || {}),
      },
      body: body ? JSON.stringify(body) : undefined,
      ...config,
    });
    if (!res.ok) {
      const errBody = await res.json().catch(() => ({}));
      throw new Error(errBody.detail || `HTTP ${res.status}: ${res.statusText}`);
    }
    const data = await res.json();
    return { data, status: res.status, statusText: res.statusText };
  },

  async put<T = any>(url: string, body?: any, config?: RequestInit): Promise<ApiResponse<T>> {
    const fullUrl = url.startsWith("http") ? url : `${BASE_URL}${url}`;
    const res = await fetch(fullUrl, {
      method: "PUT",
      headers: {
        "Content-Type": "application/json",
        ...getAuthHeaders(),
        ...(config?.headers || {}),
      },
      body: body ? JSON.stringify(body) : undefined,
      ...config,
    });
    if (!res.ok) {
      const errBody = await res.json().catch(() => ({}));
      throw new Error(errBody.detail || `HTTP ${res.status}: ${res.statusText}`);
    }
    const data = await res.json();
    return { data, status: res.status, statusText: res.statusText };
  },

  async delete<T = any>(url: string, config?: RequestInit): Promise<ApiResponse<T>> {
    const fullUrl = url.startsWith("http") ? url : `${BASE_URL}${url}`;
    const res = await fetch(fullUrl, {
      method: "DELETE",
      headers: {
        "Content-Type": "application/json",
        ...getAuthHeaders(),
        ...(config?.headers || {}),
      },
      ...config,
    });
    if (!res.ok) {
      const errBody = await res.json().catch(() => ({}));
      throw new Error(errBody.detail || `HTTP ${res.status}: ${res.statusText}`);
    }
    const data = await res.json();
    return { data, status: res.status, statusText: res.statusText };
  },
};

export default apiClient;
