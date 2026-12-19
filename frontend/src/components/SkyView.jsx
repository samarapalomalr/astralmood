import { useEffect, useState } from "react";
import { api } from "../api.js";
import MoonIcon from "./MoonIcon.jsx";
import { ASPECT_COLOR, ELEMENT_COLOR, glyph } from "../astro.js";

export default function SkyView({ profile, onAsk }) {
  const [sky, setSky] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let alive = true;
    setError("");
    api.sky(profile).then((s) => alive && setSky(s)).catch((e) => alive && setError(e.message));
    return () => { alive = false; };
  }, [profile]);

  if (error) return <section className="empty-state"><p className="form-error">{error}</p></section>;
  if (!sky) return <section className="empty-state"><p className="muted">Calculando o céu de agora…</p></section>;
  const when = new Date(sky.datetime_utc).toLocaleString("pt-BR", { dateStyle: "long", timeStyle: "short" });
  const ph = sky.moon_phase;
  return (
    <section className="sky-view">
      <header className="view-head">
        <div>
          <h2>Céu de agora</h2>
          <p className="muted">{when}, posições geocêntricas calculadas no momento.</p>
        </div>
        <button className="btn ghost" onClick={() => onAsk(profile ? "O que o céu de agora está ativando no meu mapa?" : "Como está o céu hoje?")}>
          Perguntar sobre hoje
        </button>
      </header>
      <div className="sky-grid">
        <div className="moon-card">
          <MoonIcon elongation={ph.elongation} size={96} />
          <div>
            <p className="moon-name">{ph.name}</p>
            <p className="muted">{Math.round(ph.illumination * 100)}% iluminada, Lua em {sky.points.find((p) => p.key === "moon").sign}</p>
            {sky.retrogrades.length > 0 && <p className="muted">Retrógrados: {sky.retrogrades.join(", ")}</p>}
          </div>
        </div>
        <ul className="sky-list">
          {sky.points.map((p) => (
            <li key={p.key}>
              <span className="g">{glyph(p.glyph)}</span>
              <span className="n">{p.name}</span>
              <span className="s" style={{ color: ELEMENT_COLOR[p.element] }}>{p.label}</span>
              {p.retrograde && <abbr title="retrógrado" className="retro">℞</abbr>}
            </li>
          ))}
        </ul>
        <div>
          <h3>Aspectos no céu</h3>
          <ul className="aspects">
            {sky.aspects.slice(0, 8).map((a, i) => (
              <li key={i}><span className="dot" style={{ background: ASPECT_COLOR[a.nature] }} aria-hidden="true" />
                {a.a_name} <b>{a.aspect}</b> {a.b_name}</li>
            ))}
          </ul>
          {sky.transits && (
            <>
              <h3>Trânsitos no seu mapa</h3>
              {sky.transits.length ? (
                <ul className="aspects">
                  {sky.transits.map((a, i) => (
                    <li key={i}><span className="dot" style={{ background: ASPECT_COLOR[a.nature] }} aria-hidden="true" />
                      {a.a_name} <b>{a.aspect}</b> {a.b_name} natal</li>
                  ))}
                </ul>
              ) : <p className="muted">Nenhum trânsito exato nos seus pontos pessoais agora.</p>}
            </>
          )}
        </div>
      </div>
    </section>
  );
}
