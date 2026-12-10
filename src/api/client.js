const BASE = "";

async function request(path, options = {}) {
  const url = BASE + path;
  const headers = { "Content-Type": "application/json" };
  if (options.headers) Object.assign(headers, options.headers);
  const res = await fetch(url, { ...options, headers });
  if (!res.ok) {
    const body = await res.text();
    throw new Error(`API 오류 (${res.status}): ${body}`);
  }
  const text = await res.text();
  if (!text) return null;
  try { return JSON.parse(text); } catch { return text; }
}

export const api = {
  createSession: (data) =>
    request("/api/sessions", {
      method: "POST",
      body: JSON.stringify({
        region: data.region,
        budget_str: data.budget_str,
        situation: data.situation || undefined,
        currency: "KRW",
        situation_profile: data.situation_profile || undefined,
      }),
    }),
  getSession: (id) => request(`/api/sessions/${id}`),
  addAccommodation: (sessionId, data) =>
    request(`/api/sessions/${sessionId}/accommodations`, {
      method: "POST",
      body: JSON.stringify({
        name: data.name,
        address: data.address,
        nearest_station: data.nearest_station,
        url: data.url || undefined,
        source_1: data.source_1 || undefined,
        source_2: data.source_2 || undefined,
      }),
    }),
  deleteAccommodation: (id) => request(`/api/accommodations/${id}`, { method: "DELETE" }),
  calcResults: (sessionId, data) =>
    request(`/api/sessions/${sessionId}/results/calc`, {
      method: "POST",
      body: JSON.stringify({
        accommodations_results: data.accommodations_results,
        auto_calc_scores: true,
        situation_profile: data.situation_profile || undefined,
      }),
    }),
  getExport: (sessionId) => request(`/api/sessions/${sessionId}/export`),
};
