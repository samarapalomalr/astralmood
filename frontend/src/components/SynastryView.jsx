import { useState } from "react";
import { api, store } from "../api.js";
import BirthForm from "./BirthForm.jsx";
import ChartWheel from "./ChartWheel.jsx";
import { ASPECT_COLOR, ELEMENT_LABEL } from "../astro.js";

const KEY_NAMES = { sun: "Sol", moon: "Lua", venus: "Vênus", mars: "Marte", asc: "Ascendente" };

export default function SynastryView({ profile, onAsk, onEdit }) {
  const [other, setOther] = useState(() => store.get("astralmood.other"));
  const [result, setResult] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  if (!profile) {
    return (
      <section className="empty-state">
        <h2>Compatibilidade</h2>
        <p>Primeiro preencha os seus dados; depois é só informar os da outra pessoa.</p>
        <button className="btn" onClick={onEdit}>Preencher meus dados</button>
      </section>
    );
  }

  async function compare(b) {
    setBusy(true); setError("");
    try {
      setOther(b); store.set("astralmood.other", b);
      setResult(await api.synastry(profile, b));
    } catch (e) { setError(e.message); } finally { setBusy(false); }
  }

  const s = result?.synastry;
  return (
    <section className="syn-view">
      <header className="view-head">
        <div>
          <h2>Compatibilidade</h2>
          <p className="muted">A sinastria compara os planetas de {profile.name || "você"} com os de outra pessoa.</p>
        </div>
      </header>
      <div className="syn-grid">
        <div className="panel">
          <h3>Outra pessoa</h3>
          <BirthForm idPrefix="b" initial={other} submitLabel="Comparar mapas" busy={busy} onSubmit={compare} />
          {error && <p className="form-error" role="alert">{error}</p>}
        </div>
        {s ? (
          <div className="syn-result">
            <div className="harmony">
              <Gauge value={s.harmony} />
              <div>
                <p className="harmony-title">{s.names[0]} e {s.names[1]}</p>
                <p className="muted">
                  {s.counts["harmônico"]} aspectos harmônicos, {s.counts.tenso} tensos e {s.counts.neutro} conjunções.
                  O índice resume esses aspectos de forma simbólica; não mede o futuro de ninguém.
                </p>
                <button className="btn ghost" onClick={() => onAsk(
                  `Faz uma leitura da minha sinastria com ${s.names[1]} (nascimento em ${other.date}${other.time ? " às " + other.time : ""}, ${other.city})`)}>
                  Pedir leitura da relação
                </button>
              </div>
            </div>
            <div className="syn-cols">
              <div>
                <h3>Elementos lado a lado</h3>
                <ul className="pairs">
                  {Object.entries(s.elements).filter(([, v]) => v.relation).map(([k, v]) => (
                    <li key={k}>
                      <b>{KEY_NAMES[k]}</b> {ELEMENT_LABEL[v.p1]} e {ELEMENT_LABEL[v.p2]}
                      <span className={`tag ${v.relation === "desafiadores" ? "warm" : "cool"}`}>{v.relation}</span>
                    </li>
                  ))}
                </ul>
                <div className="wheel-small">
                  <ChartWheel chart={result.chart_a} outer={result.chart_b} compact size={300} />
                  <p className="muted small">Planetas de {s.names[1]} em rosa, no anel de fora.</p>
                </div>
              </div>
              <div>
                <h3>Contatos mais fortes</h3>
                <ul className="aspects">
                  {s.aspects.slice(0, 10).map((a, i) => (
                    <li key={i}>
                      <span className="dot" style={{ background: ASPECT_COLOR[a.nature] }} aria-hidden="true" />
                      {a.a_name} de {s.names[0]} <b>{a.aspect}</b> {a.b_name} de {s.names[1]}
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          </div>
        ) : (
          <div className="syn-placeholder muted">
            <p>O resultado aparece aqui: índice de harmonia, elementos lado a lado e os aspectos mais fortes entre os dois mapas.</p>
          </div>
        )}
      </div>
    </section>
  );
}

function Gauge({ value }) {
  const a = Math.PI * (1 - value / 100);
  const x = 60 + 48 * Math.cos(a), y = 60 - 48 * Math.sin(a);
  return (
    <svg viewBox="0 0 120 70" width="150" role="img" aria-label={`Harmonia ${value} de 100`}>
      <path d="M12 60 A48 48 0 0 1 108 60" fill="none" stroke="#3a3478" strokeWidth="9" strokeLinecap="round" />
      <path d={`M12 60 A48 48 0 0 1 ${x.toFixed(2)} ${y.toFixed(2)}`} fill="none" stroke="#e6c27a" strokeWidth="9" strokeLinecap="round" />
      <text x="60" y="58" textAnchor="middle" className="gauge-num">{value}</text>
    </svg>
  );
}
