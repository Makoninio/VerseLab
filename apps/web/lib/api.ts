import axios from "axios";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export const api = axios.create({
  baseURL: API_BASE,
  headers: { "Content-Type": "application/json" },
});

api.interceptors.request.use((config) => {
  if (typeof window !== "undefined") {
    const token = localStorage.getItem("verselab_token");
    if (token) config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401 && typeof window !== "undefined") {
      localStorage.removeItem("verselab_token");
      window.location.href = "/login";
    }
    return Promise.reject(err);
  }
);

// Auth
export const authApi = {
  signup: (email: string, password: string) =>
    api.post<{ access_token: string }>("/auth/signup", { email, password }),
  login: (email: string, password: string) =>
    api.post<{ access_token: string }>("/auth/login", { email, password }),
  me: () => api.get("/auth/me"),
};

// Projects
export const projectsApi = {
  list: () => api.get("/projects"),
  create: (data: object) => api.post("/projects", data),
  get: (id: string) => api.get(`/projects/${id}`),
  update: (id: string, data: object) => api.patch(`/projects/${id}`, data),
  delete: (id: string) => api.delete(`/projects/${id}`),
};

// Audio
export const audioApi = {
  upload: (projectId: string, file: File) => {
    const form = new FormData();
    form.append("file", file);
    return api.post(`/projects/${projectId}/audio`, form, {
      headers: { "Content-Type": "multipart/form-data" },
    });
  },
  get: (projectId: string) => api.get(`/projects/${projectId}/audio`),
  getAnalysis: (audioId: string) => api.get(`/audio/${audioId}/analysis`),
  reanalyze: (audioId: string) => api.post(`/audio/${audioId}/reanalyze`),
};

// Lyrics
export const lyricsApi = {
  list: (projectId: string) => api.get(`/projects/${projectId}/lyrics`),
  update: (projectId: string, sectionId: string, data: object) =>
    api.patch(`/projects/${projectId}/lyrics/${sectionId}`, data),
  generate: (projectId: string, data: object) =>
    api.post(`/projects/${projectId}/lyrics/generate`, data),
  rewrite: (projectId: string, data: object) =>
    api.post(`/projects/${projectId}/lyrics/rewrite`, data),
  analyze: (projectId: string, sectionId: string) =>
    api.post(`/projects/${projectId}/lyrics/analyze`, { section_id: sectionId }),
};

// FlowFit
export const flowfitApi = {
  analyze: (projectId: string, sectionId: string, flowMode: string) =>
    api.post(`/projects/${projectId}/flowfit/analyze`, {
      lyric_section_id: sectionId,
      flow_mode: flowMode,
    }),
  getLatest: (projectId: string) => api.get(`/projects/${projectId}/flowfit/latest`),
};

// Export
export const exportApi = {
  export: (projectId: string, format: "txt" | "json") =>
    api.post(`/projects/${projectId}/export`, { format }),
};
