const BASE = import.meta.env.VITE_API || "/api";
export const lang = () => localStorage.getItem("lang") || "uz";
export async function api(path, { method = "GET", body, auth } = {}) {
  const sep = path.includes("?") ? "&" : "?", h = { "Content-Type": "application/json" }, tok = localStorage.getItem("access");
  if (auth && tok) h.Authorization = "Bearer " + tok;
  const r = await fetch(`${BASE}${path}${sep}lang=${lang()}`, { method, headers: h, body: body && JSON.stringify(body) });
  const d = await r.json().catch(() => null) ?? {};
  // API o'rniga HTML kelsa (VITE_API sozlanmagan), buni xato deb hisoblaymiz
  if (r.ok && r.status !== 204 && !r.headers.get("content-type")?.includes("json")) throw { detail: "API manzili noto'g'ri (VITE_API)." };
  if (!r.ok) { try { Object.defineProperty(d, "_status", { value: r.status }); } catch { } throw d; } return d;
}
export const errText = e => e?.detail || Object.values(e || {}).flat().join(" ") || "Error";
