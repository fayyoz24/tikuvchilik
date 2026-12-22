import { Routes, Route, NavLink, Link, useLocation } from "react-router-dom"; import { useEffect } from "react";
import { useApp } from "./store"; import { Home, Shop, Blog, Post, Contact, Orders } from "./pages"; import { Sheet } from "./sheets";

const PATH = { home: "/", shop: "/shop", blog: "/blog", contact: "/contact" };
const ICON = { home: "M3 11l9-8 9 8M5 10v10h5v-6h4v6h5V10", shop: "M8 3L3 7l3 3 2-1v12h8V9l2 1 3-3-5-4a4 4 0 01-8 0z", blog: "M5 4h14v16H5zM9 9h6M9 13h6", contact: "M4 5h16v12H8l-4 3z", cart: "M5 8h14l-1 12H6zM9 8a3 3 0 016 0" };
const Ico = ({ d }) => <svg viewBox="0 0 24 24" aria-hidden="true"><path d={d} /></svg>;

export default function App() {
  const { error, reload, lang, setLang, t, site, cart, setSheet, authed, logout, toast, sheet } = useApp(), s = site.settings, { pathname } = useLocation();
  useEffect(() => { window.scrollTo(0, 0); }, [pathname]);
  const n = cart.reduce((a, i) => a + i.qty, 0);
  return <>
    <header className="head"><div className="wrap top"><Link to="/" className="logo">{s.logo ? <img src={s.logo} alt={s.brand_name} /> : null}<span>{s.brand_name}</span></Link>
      <div className="lang">{authed && <Link to="/orders" className="ordbtn" aria-label={t.orders}><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 3h12v18l-3-2-3 2-3-2-3 2zM9 8h6M9 12h6" /></svg><span>{t.orders}</span></Link>}{["uz", "ru", "en"].map(l => <button key={l} className={l === lang ? "on" : ""} onClick={() => setLang(l)}>{l.toUpperCase()}</button>)}
        <button onClick={() => authed ? logout() : setSheet({ type: "auth", mode: "login" })}>{authed ? t.logout : t.login}</button></div></div></header>
    <main>{error && <div className="wrap"><div className="demo" style={{ display: "flex", gap: 12, alignItems: "center", justifyContent: "space-between" }}>{t.offline}<button className="chip" onClick={reload}>{t.retry}</button></div></div>}<Routes><Route path="/" element={<Home />} /><Route path="/shop" element={<Shop />} /><Route path="/blog" element={<Blog />} /><Route path="/blog/:id" element={<Post />} /><Route path="/contact" element={<Contact />} /><Route path="/orders" element={<Orders />} /></Routes>
      <div className="wrap"><footer className="foot"><div>{s.footer}</div><div>{s.address} · {s.phone}</div><div>© {new Date().getFullYear()} {s.brand_name}</div></footer></div></main>
    <nav aria-label={t.nav}>
      {site.menu.map(m => <NavLink key={m.key} to={PATH[m.key]} end={m.key === "home"}><Ico d={ICON[m.key]} />{m.label}</NavLink>)}
      <button onClick={() => setSheet({ type: "cart" })}><Ico d={ICON.cart} />{t.cart}{n > 0 && <i>{n}</i>}</button>
    </nav>
    {toast && !sheet && <div className="toast" role="status" aria-live="polite"><span>{toast}</span><button onClick={() => setSheet({ type: "cart" })}>{t.openCart}</button></div>}
    <Sheet /></>;
}
