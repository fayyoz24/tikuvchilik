const BASE = import.meta.env.VITE_API || "/api";
export const lang = () => localStorage.getItem("lang") || "uz";
export async function api(path, { method = "GET", body, auth } = {}) {
  const sep = path.includes("?") ? "&" : "?", h = { "Content-Type": "application/json" }, tok = localStorage.getItem("access");
  if (auth && tok) h.Authorization = "Bearer " + tok;
  const r = await fetch(`${BASE}${path}${sep}lang=${lang()}`, { method, headers: h, body: body && JSON.stringify(body) });
  const d = await r.json().catch(() => ({}));
  if (!r.ok) { try { Object.defineProperty(d, "_status", { value: r.status }); } catch { } throw d; } return d;
}
export const errText = e => e?.detail || Object.values(e || {}).flat().join(" ") || "Error";
