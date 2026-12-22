import { createContext, useContext, useEffect, useRef, useState } from "react";
import { api, lang as getLang } from "./api"; import { T } from "./i18n";
const Ctx = createContext(); export const useApp = () => useContext(Ctx);
const list = d => { const a = d.results ?? d; return Array.isArray(a) ? a : []; };
const retry = async (fn, n = 4) => { for (let i = 0; ; i++) { try { return await fn(); } catch (e) { if (i >= n) throw e; await new Promise(r => setTimeout(r, 800 * (i + 1))); } } };

export function Provider({ children }) {
  const [lang, setLang] = useState(getLang());
  const [site, setSite] = useState({ settings: {}, menu: [], blocks: {}, steps: [], testimonials: [] });
  const [cats, setCats] = useState([]), [products, setProducts] = useState([]), [sheet, setSheet] = useState(null);
  const [cart, setCart] = useState(() => JSON.parse(localStorage.getItem("cart") || "[]"));
  const [error, setError] = useState(false), [tick, setTick] = useState(0);
  const [authed, setAuthed] = useState(!!localStorage.getItem("access"));
  const [toast, setToast] = useState(""), timer = useRef(null);
  const t = T[lang], cur = n => `${(n * 1000).toLocaleString("ru-RU")} ${t.cur}`;

  useEffect(() => {
    localStorage.setItem("lang", lang); document.documentElement.lang = lang;
    let off = false; setError(false);
    const load = (path, ok) => retry(() => api(path)).then(d => !off && ok(d)).catch(() => !off && setError(true));
    load("/site/", setSite); load("/categories/", d => setCats(list(d))); load("/products/?page_size=100", d => setProducts(list(d)));
    return () => { off = true; };
  }, [lang, tick]);
  useEffect(() => { localStorage.setItem("cart", JSON.stringify(cart)); }, [cart]);
  useEffect(() => { // admin panelidagi ranglar va SEO
    const s = site.settings, r = document.documentElement.style;
    if (s.color_primary) r.setProperty("--brand", s.color_primary);
    if (s.color_accent) r.setProperty("--gold", s.color_accent);
    if (s.color_dark) { r.setProperty("--night", s.color_dark); r.setProperty("--dark", s.color_dark); }
    if (s.brand_name) document.title = s.brand_name;
    document.querySelector('meta[name="description"]')?.setAttribute("content", s.meta || "");
  }, [site]);

  const notify = msg => { setToast(msg); clearTimeout(timer.current); timer.current = setTimeout(() => setToast(""), 2600); };
  const add = p => { setCart(c => c.some(i => i.id === p.id) ? c.map(i => i.id === p.id ? { ...i, qty: i.qty + 1 } : i) : [...c, { id: p.id, name: p.name, price: p.price, image: p.image, qty: 1 }]); setSheet(null); notify("✓ " + t.added + ": " + p.name); };
  const change = (id, d) => setCart(c => c.map(i => i.id === id ? { ...i, qty: i.qty + d } : i).filter(i => i.qty > 0));
  const logout = () => { localStorage.removeItem("access"); localStorage.removeItem("refresh"); setAuthed(false); };
  return <Ctx.Provider value={{ error, reload: () => setTick(x => x + 1), lang, setLang, t, cur, site, cats, products, cart, setCart, add, change, sheet, setSheet, authed, setAuthed, logout, toast }}>{children}</Ctx.Provider>;
}
