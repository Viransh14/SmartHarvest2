import axios from "axios";

// In dev, Vite proxies /api -> backend, so baseURL can stay empty.
export const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "",
  timeout: 120_000,
});

export interface HealthResponse {
  status: string;
  gee: "ok" | "unavailable";
  gee_detail: {
    initialized: boolean;
    auth_method: string | null;
    project: string | null;
    error: string | null;
  };
  cache: { size: number; directory: string; disabled: boolean };
}

export async function getHealth(): Promise<HealthResponse> {
  const { data } = await api.get<HealthResponse>("/api/health");
  return data;
}
