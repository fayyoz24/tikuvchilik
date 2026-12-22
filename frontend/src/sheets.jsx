import { useState } from "react"; import { useNavigate } from "react-router-dom";
import { useApp } from "./store"; import { api, errText } from "./api"; import { PhoneField } from "./phone";
const Ph = ({ p }) => p.image ? <img src={p.image} alt={p.name} /> : null;

export function Sheet() {
  const { sheet, setSheet, t } = useApp(); if (!sheet) return null;
  const C = { product: ProductSheet, cart: CartSheet, auth: AuthSheet, done: Done }[sheet.type];
  return <div className="veil on" onClick={e => e.target === e.currentTarget && setSheet(null)} role="dialog" aria-modal="true">
    <div className="sheet"><button className="x" aria-label={t.close} onClick={() => setSheet(null)}>×</button><C {...sheet} /></div></div>;
}
function ProductSheet({ p }) {
  const { t, cur, add } = useApp(), pics = [p.image, ...(p.images || [])].filter(Boolean);
  return <><div className="gal">{pics.map(s => <img key={s} src={s} alt={p.name} />)}</div>
    <h2 style={{ margin: "8px 0" }}>{p.name}</h2><div className="price" style={{ fontSize: 20 }}>{cur(p.price)}{p.old_price && <s>{cur(p.old_price)}</s>}</div>
    <p style={{ margin: "12px 0", color: "var(--mute)", whiteSpace: "pre-line" }}>{p.description}</p>
    {p.in_stock ? <button className="btn" onClick={() => add(p)}>{t.add}</button> : <p><b>{t.out}</b></p>}</>;
}
function CartSheet() {
  const { t, cur, cart, change, setCart, setSheet, authed, logout } = useApp(), nav = useNavigate(), [msg, setMsg] = useState("");
  if (!cart.length) return <><h2>{t.empty}</h2><p style={{ margin: "10px 0 18px", color: "var(--mute)" }}>{t.emptyHint}</p><button className="btn" onClick={() => { setSheet(null); nav("/shop"); }}>{t.toShop}</button></>;
  const total = cart.reduce((a, i) => a + i.price * i.qty, 0);
  const submit = async e => {
    e.preventDefault(); if (!authed) return setSheet({ type: "auth", mode: "login" });
    try { await api("/orders/", { method: "POST", auth: 1, body: { ...Object.fromEntries(new FormData(e.target)), items: cart.map(i => ({ product: i.id, qty: i.qty })) } }); setCart([]); setSheet({ type: "done" }); }
    catch (er) { if (er?._status === 401) { logout(); setSheet({ type: "auth", mode: "login" }); } else setMsg(errText(er)); }
  };
  return <><h2>{t.cart}</h2>
    {cart.map(i => <div className="row" key={i.id}>{i.image ? <img src={i.image} alt="" loading="lazy" decoding="async" /> : <img alt="" />}<div className="t"><b>{i.name}</b><br /><span className="price">{cur(i.price)}</span></div>
      <div className="qty"><button onClick={() => change(i.id, -1)} aria-label="−">−</button> {i.qty} <button onClick={() => change(i.id, 1)} aria-label="+">+</button></div></div>)}
    <h3 style={{ margin: "16px 0" }}>{t.total}: {cur(total)}</h3>
    <form onSubmit={submit}><input name="name" placeholder={t.name} required autoComplete="name" /><PhoneField required /><input name="address" placeholder={t.address} required /><textarea name="note" placeholder={t.note} />
      <button className="btn" type="submit">{authed ? t.order : t.loginOrder}</button><div className="msg err">{msg}</div></form></>;
}
function AuthSheet({ mode }) {
  const { t, setSheet, setAuthed } = useApp(), [reg, setReg] = useState(mode === "reg"), [msg, setMsg] = useState("");
  const submit = async e => {
    e.preventDefault(); const f = Object.fromEntries(new FormData(e.target));
    try {
      if (reg) await api("/auth/register/", { method: "POST", body: f });
      const r = await api("/auth/login/", { method: "POST", body: { username: f.phone, password: f.password } });
      localStorage.setItem("access", r.access); localStorage.setItem("refresh", r.refresh); setAuthed(true); setSheet({ type: "cart" });
    } catch (er) { setMsg(errText(er)); }
  };
  return <><h2>{reg ? t.register : t.login}</h2>
    <form onSubmit={submit} style={{ marginTop: 14 }}>{reg && <input name="first_name" placeholder={t.first} />}<PhoneField required />
      <input name="password" type="password" placeholder={t.password} minLength={6} required /><button className="btn" type="submit">{reg ? t.register : t.login}</button><div className="msg err">{msg}</div>
      <button type="button" className="chip" onClick={() => setReg(!reg)}>{reg ? t.haveAcc : t.newAcc}</button></form></>;
}
function Done() { const { t, setSheet } = useApp(), nav = useNavigate(); return <><h2>{t.done}</h2><p style={{ margin: "10px 0 18px", color: "var(--mute)" }}>{t.doneText}</p><div className="btns"><button className="btn" onClick={() => { setSheet(null); nav("/orders"); }}>{t.orders}</button><button className="btn alt" onClick={() => setSheet(null)}>{t.close}</button></div></>; }
