import { api } from "@/lib/api";
import type {
  Analysis,
  DashboardStats,
  Report,
  ReportListResponse,
  Startup,
  StartupListResponse,
  TokenResponse,
  UserProfile,
} from "@/types";

export const authApi = {
  register: (data: { email: string; password: string; full_name: string }) =>
    api.post<TokenResponse>("/auth/register", data),
  login: (data: { email: string; password: string }) =>
    api.post<TokenResponse>("/auth/login", data),
  googleLogin: (id_token: string) =>
    api.post<TokenResponse>("/auth/google", { id_token }),
  verifyEmail: (token: string) =>
    api.post<{ message: string }>("/auth/verify-email", { token }),
  resendVerification: () => api.post<{ message: string }>("/auth/resend-verification"),
  logout: (refresh_token: string) =>
    api.post("/auth/logout", { refresh_token }),
};

export const userApi = {
  getProfile: () => api.get<UserProfile>("/users/me"),
  updateProfile: (data: Partial<UserProfile>) => api.patch<UserProfile>("/users/me", data),
  changePassword: (data: { current_password: string; new_password: string }) =>
    api.post("/users/me/change-password", data),
};

export const startupApi = {
  create: (data: Omit<Startup, "id" | "user_id" | "status" | "created_at" | "updated_at" | "investor_readiness_score">) =>
    api.post<Startup>("/startups", data),
  list: (params?: { page?: number; page_size?: number; search?: string; industry?: string }) =>
    api.get<StartupListResponse>("/startups", { params }),
  get: (id: string) => api.get<Startup>(`/startups/${id}`),
  update: (id: string, data: Partial<Startup>) => api.patch<Startup>(`/startups/${id}`, data),
  delete: (id: string) => api.delete(`/startups/${id}`),
};

export const analysisApi = {
  list: (startupId: string) => api.get<Analysis[]>(`/startups/${startupId}/analyses`),
  run: (startupId: string, analysis_type: string) =>
    api.post<Analysis>(`/startups/${startupId}/analyses/run`, { analysis_type }),
  runAll: (startupId: string) =>
    api.post(`/startups/${startupId}/analyses/run-all`),
  get: (startupId: string, analysisId: string) =>
    api.get<Analysis>(`/startups/${startupId}/analyses/${analysisId}`),
};

export const reportApi = {
  create: (startupId: string, data: { title: string; description?: string; include_analyses?: string[] }) =>
    api.post<Report>("/reports", data, { params: { startup_id: startupId } }),
  list: (params?: { page?: number; search?: string; startup_id?: string }) =>
    api.get<ReportListResponse>("/reports", { params }),
  get: (id: string) => api.get<Report>(`/reports/${id}`),
  download: (id: string) =>
    api.get(`/reports/${id}/download`, { responseType: "blob" }),
  delete: (id: string) => api.delete(`/reports/${id}`),
};

export const dashboardApi = {
  getStats: () => api.get<DashboardStats>("/dashboard/stats"),
};
