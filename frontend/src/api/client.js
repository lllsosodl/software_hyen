// 숙소추천 — API 클라이언트
const BASE = "/api";

async function request(path, options = {}) {
  const res = await fetch(BASE + path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || `HTTP ${res.status}`);
  }
  return res.json();
}

export const api = {
  // 세션
  listSessions: () => request("/sessions"),
  getSession: (id) => request(`/sessions/${id}`),
  createSession: (data) => request("/sessions", { method: "POST", body: JSON.stringify(data) }),
  updateSession: (id, data) => request(`/sessions/${id}`, { method: "PUT", body: JSON.stringify(data) }),
  deleteSession: (id) => request(`/sessions/${id}`, { method: "DELETE" }),

  // 숙소
  addAccommodation: (sessionId, data) =>
    request(`/sessions/${sessionId}/accommodations`, { method: "POST", body: JSON.stringify(data) }),
  getAccommodation: (id) => request(`/accommodations/${id}`),
  updateAccommodation: (id, data) =>
    request(`/accommodations/${id}`, { method: "PUT", body: JSON.stringify(data) }),
  deleteAccommodation: (id) => request(`/accommodations/${id}`, { method: "DELETE" }),

  // 결과
  addResults: (sessionId, data) =>
    request(`/sessions/${sessionId}/results`, { method: "POST", body: JSON.stringify(data) }),
  calcResults: (sessionId, data) =>
    request(`/sessions/${sessionId}/results/calc`, { method: "POST", body: JSON.stringify(data) }),
  getResults: (sessionId) => request(`/sessions/${sessionId}/results`),

  // Export (최종 출력)
  getExport: (sessionId) => request(`/sessions/${sessionId}/export`),
};
