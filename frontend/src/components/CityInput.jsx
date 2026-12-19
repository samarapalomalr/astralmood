import { useEffect, useRef, useState } from "react";
import { api } from "../api.js";

/** Campo de cidade com sugestões (latitude, longitude e fuso vêm junto). */
export default function CityInput({ id, value, onChange }) {
  const [text, setText] = useState(value?.label || "");
  const [options, setOptions] = useState([]);
  const [open, setOpen] = useState(false);
  const [active, setActive] = useState(0);
  const timer = useRef();

  useEffect(() => { setText(value?.label || ""); }, [value?.label]);

  function type(t) {
    setText(t);
    onChange(null);
    clearTimeout(timer.current);
    if (t.trim().length < 2) { setOptions([]); return; }
    timer.current = setTimeout(async () => {
      try {
        const { results } = await api.cities(t);
        setOptions(results); setActive(0); setOpen(true);
      } catch { setOptions([]); }
    }, 280);
  }

  function pick(c) {
    onChange(c); setText(c.label); setOpen(false);
  }

  return (
    <div className="city">
      <input id={id} value={text} autoComplete="off" placeholder="Comece a digitar…"
        role="combobox" aria-expanded={open && options.length > 0} aria-controls={`${id}-list`}
        onChange={(e) => type(e.target.value)}
        onBlur={() => setTimeout(() => setOpen(false), 150)}
        onFocus={() => options.length && setOpen(true)}
        onKeyDown={(e) => {
          if (!open || !options.length) return;
          if (e.key === "ArrowDown") { e.preventDefault(); setActive((a) => (a + 1) % options.length); }
          if (e.key === "ArrowUp") { e.preventDefault(); setActive((a) => (a - 1 + options.length) % options.length); }
          if (e.key === "Enter") { e.preventDefault(); pick(options[active]); }
          if (e.key === "Escape") setOpen(false);
        }} />
      {open && options.length > 0 && (
        <ul id={`${id}-list`} className="city-list" role="listbox">
          {options.map((c, i) => (
            <li key={c.label + i} role="option" aria-selected={i === active}
              className={i === active ? "active" : ""} onMouseDown={() => pick(c)}>
              <b>{c.name}</b> <span>{[c.admin1, c.country].filter(Boolean).join(", ")}</span>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
