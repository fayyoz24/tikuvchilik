import { useEffect, useRef, useState } from "react";
import { useApp } from "./store";

// O'zbekiston operator va shahar kodlari (backend bilan bir xil)
const UZ_CODES = ["20", "33", "50", "55", "61", "62", "65", "66", "67", "69", "70", "71", "72", "73", "74", "75", "76", "77", "78", "79", "88", "90", "91", "93", "94", "95", "97", "98", "99"];
export const phoneOk = d => d.length === 9 && UZ_CODES.includes(d.slice(0, 2));
const fmt = d => [d.slice(0, 2), d.slice(2, 5), d.slice(5, 7), d.slice(7, 9)].filter(Boolean).join(" ");
const digits = raw => { let d = raw.replace(/\D/g, ""); if (d.length > 9 && d.startsWith("998")) d = d.slice(3); return d.slice(0, 9); };

/** +998 doim turadi, foydalanuvchi faqat 9 ta raqam yozadi. Formada `phone` nomli yashirin maydon sifatida ketadi (+998901234567). */
export function PhoneField({ required }) {
  const { t } = useApp(), [d, setD] = useState(""), ref = useRef(null), ok = phoneOk(d);
  useEffect(() => { ref.current?.setCustomValidity(d || required ? (ok ? "" : t.phoneBad) : ""); }, [d, ok, required, t]);
  return <>
    <div className={"phone" + (d && !ok ? " bad" : "")}><span aria-hidden="true">+998</span>
      <input ref={ref} type="tel" inputMode="numeric" autoComplete="tel-national" placeholder="90 123 45 67" aria-label={t.tel} required={required} value={fmt(d)} onChange={e => setD(digits(e.target.value))} />
      <input type="hidden" name="phone" value={d ? "+998" + d : ""} /></div>
    {d && !ok && <small className="msg err">{t.phoneBad}</small>}</>;
}
