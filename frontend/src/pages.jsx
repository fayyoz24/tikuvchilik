import { useEffect, useState } from "react"; import { Link, useParams, useNavigate } from "react-router-dom";
import { useApp } from "./store"; import { api, errText } from "./api"; import { PhoneField } from "./phone";

export const Card = ({ p }) => { const { cur, setSheet } = useApp();
  return <button className="card" onClick={() => setSheet({ type: "product", p })}><div className="ph">{p.image && <img src={p.image} alt={p.name} loading="lazy" decoding="async" />}{p.badge && <span className="badge">{p.badge}</span>}</div>
    <div className="in"><h3>{p.name}</h3><div className="price">{cur(p.price)}{p.old_price && <s>{cur(p.old_price)}</s>}</div></div></button>; };

const Btn = ({ b }) => b?.button ? <Link className="btn" to={b.button_link || "/shop"}>{b.button}</Link> : null;

export function Home() {
  const { t, site, products } = useApp(), { settings: s, blocks: b, steps, testimonials } = site, hero = b.hero || {};
  const pics = [hero.image, ...products.map(p => p.image)].filter(Boolean).slice(0, 3), feat = products.filter(p => p.is_featured).slice(0, 4);
  return <div className="wrap">
    <div className="hero"><h1>{hero.title || s.brand_name}</h1><div className="lead"><p>{hero.text}</p><div className="btns"><Btn b={hero} /><Link className="btn alt" to="/contact">{t.write}</Link></div></div></div>
    <div className="strip">{pics.map(x => <img key={x} src={x} alt="" />)}</div>
    {s.show_stats && <div className="stats"><div><strong>{s.stat_products}+</strong><span>{t.stat1}</span></div><div><strong>{s.stat_clients}+</strong><span>{t.stat2}</span></div><div><strong>{s.stat_masters}+</strong><span>{t.stat3}</span></div></div>}
    {b.about && <><h2>{b.about.title}</h2><p className="art" style={{ color: "var(--mute)", whiteSpace: "pre-line" }}>{b.about.text}</p></>}
    {steps.length > 0 && <><h2>{b.steps?.title}</h2><div className="steps">{steps.map(x => <div key={x.id}><h3>{x.title}</h3><p>{x.text}</p></div>)}</div></>}
    {feat.length > 0 && <><h2>{t.featured}</h2><div className="grid">{feat.map(p => <Card key={p.id} p={p} />)}</div></>}
    {testimonials.length > 0 && <><h2>{t.reviews}</h2><div className="rev">{testimonials.map(x => <blockquote key={x.id}>{x.text}<b>{x.name}</b></blockquote>)}</div></>}
    {b.cta && <div className="cta"><h2 style={{ margin: 0 }}>{b.cta.title}</h2><p>{b.cta.text}</p><Btn b={b.cta} /></div>}</div>;
}
export function Shop() {
  const { t, cats, products } = useApp(), [cat, setCat] = useState("all"), [q, setQ] = useState(""), [sort, setSort] = useState("new");
  const list = products.filter(p => (cat === "all" || p.category_slug === cat) && p.name.toLowerCase().includes(q.trim().toLowerCase())).sort((a, b) => sort === "new" ? 0 : (a.price - b.price) * (sort === "up" ? 1 : -1));
  return <div className="wrap"><h2>{t.all}</h2><input className="q" type="search" placeholder={t.search} value={q} onChange={e => setQ(e.target.value)} />
    <select className="q" value={sort} onChange={e => setSort(e.target.value)} aria-label={t.sort}><option value="new">{t.sortNew}</option><option value="up">{t.sortUp}</option><option value="down">{t.sortDown}</option></select>
    <div className="chips">{[{ slug: "all", name: t.all }, ...cats].map(c => <button key={c.slug} className={"chip" + (c.slug === cat ? " on" : "")} onClick={() => setCat(c.slug)}>{c.name}</button>)}</div>
    <div className="grid">{list.map(p => <Card key={p.id} p={p} />)}</div>{!list.length && <p>{t.none}</p>}</div>;
}
export function Blog() {
  const { lang, site } = useApp(), [posts, setPosts] = useState([]);
  useEffect(() => { api("/posts/").then(d => setPosts(d.results ?? d)).catch(() => {}); }, [lang]);
  return <div className="wrap"><h2>{site.menu.find(m => m.key === "blog")?.label || "Blog"}</h2><div className="posts">{posts.map(x => <Link key={x.id} to={`/blog/${x.id}`} className="post">{x.cover && <img src={x.cover} alt="" loading="lazy" decoding="async" />}<div><h3>{x.title}</h3><p>{x.body.slice(0, 160)}...</p></div></Link>)}</div></div>;
}
export function Post() {
  const { id } = useParams(), { lang, t } = useApp(), [p, setP] = useState(null);
  useEffect(() => { api(`/posts/${id}/`).then(setP).catch(() => {}); }, [id, lang]);
  return <div className="wrap art"><Link className="back" to="/blog">← {t.back}</Link>{p && <><h2>{p.title}</h2>{p.cover && <img src={p.cover} alt="" />}<p style={{ whiteSpace: "pre-line" }}>{p.body}</p></>}</div>;
}
export function Contact() {
  const { t, site } = useApp(), s = site.settings, [m, setM] = useState({ ok: true, text: "" }), [fk, setFk] = useState(0);
  const submit = async e => { e.preventDefault(); const f = e.target;
    try { await api("/contact/", { method: "POST", body: Object.fromEntries(new FormData(f)) }); setFk(k => k + 1); setM({ ok: true, text: t.sent }); } catch (er) { setM({ ok: false, text: errText(er) }); } };
  return <div className="wrap"><h2>{site.menu.find(x => x.key === "contact")?.label}</h2><div className="two">
    <div className="box"><p><b>{t.tel}:</b> {s.phone}</p><p><b>{t.addr}:</b> {s.address}</p><p><b>{t.hours}:</b> {s.work_hours}</p>
      <p>{s.instagram && <a href={s.instagram} target="_blank" rel="noreferrer">Instagram</a>} {s.telegram && <a href={s.telegram} target="_blank" rel="noreferrer">Telegram</a>} {s.whatsapp && <a href={`https://wa.me/${s.whatsapp.replace(/\D/g, "")}`} target="_blank" rel="noreferrer">WhatsApp</a>}</p></div>
    <div className="box"><h3>{t.write}</h3><form key={fk} onSubmit={submit}><input name="name" placeholder={t.name} required autoComplete="name" /><PhoneField required />
      <textarea name="message" placeholder={t.message} required /><button className="btn" type="submit">{t.send}</button><div className={"msg " + (m.ok ? "ok" : "err")}>{m.text}</div></form></div></div></div>;
}

export function Orders() {
  const { t, lang, cur, authed, logout, setSheet } = useApp(), nav = useNavigate(), [rows, setRows] = useState(null), [err, setErr] = useState("");
  useEffect(() => {
    if (!authed) { nav("/", { replace: true }); setSheet({ type: "auth", mode: "login" }); return; }
    api("/orders/", { auth: 1 }).then(d => setRows(d.results ?? d)).catch(er => {
      if (er?._status === 401) { logout(); nav("/", { replace: true }); setSheet({ type: "auth", mode: "login" }); } else setErr(t.loadFail);
    });
  }, [lang, authed]);
  const date = s => { const d = new Date(s), p = n => String(n).padStart(2, "0"); return `${p(d.getDate())}.${p(d.getMonth() + 1)}.${d.getFullYear()}, ${p(d.getHours())}:${p(d.getMinutes())}`; };
  const STEPS = ["new", "processing", "shipped", "done"];
  return <div className="wrap"><h2>{t.orders}</h2>
    {err && <p className="msg err">{err}</p>}
    {rows && !rows.length && <div className="box"><p>{t.noOrders}</p><Link className="btn" to="/shop">{t.toShop}</Link></div>}
    <div className="orders">{rows && rows.map(o => <article className="box order" key={o.id}>
      <header><div><b>{t.orderNo} №{o.id}</b><small>{date(o.created)}</small></div><span className={"st " + o.status}>{t.st[o.status] || o.status}</span></header>
      {o.status !== "cancelled" && <ol className="track">{STEPS.map((k, i) => <li key={k} className={i <= STEPS.indexOf(o.status) ? "on" : ""}>{t.st[k]}</li>)}</ol>}
      {o.lines.map((l, k) => <div className="row" key={k}>{l.image ? <img src={l.image} alt="" loading="lazy" /> : <img alt="" />}
        <div className="t"><b>{l.name}</b><br /><small>{l.qty} {t.qtyShort} × {cur(l.price)}</small></div><b className="price">{cur(l.price * l.qty)}</b></div>)}
      <footer><span>{o.address}</span><b>{t.total}: {cur(o.total)}</b></footer></article>)}</div></div>;
}
