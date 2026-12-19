import { useEffect, useState } from "react";
import { api, store } from "./api.js";
import BirthForm from "./components/BirthForm.jsx";
import Chat from "./components/Chat.jsx";
import ChartView, { formatInput } from "./components/ChartView.jsx";
import ChartWheel from "./components/ChartWheel.jsx";
import SkyView from "./components/SkyView.jsx";
import SynastryView from "./components/SynastryView.jsx";
import TarotView from "./components/TarotView.jsx";
import { ELEMENT_COLOR, glyph, pt } from "./astro.js";

const TABS = [
  ["chat", "Conversa"],
  ["chart", "Meu mapa"],
  ["syn", "Compatibilidade"],
  ["sky", "Céu de agora"],
  ["tarot", "Tarô"],
];

export default function App() {
  const [tab, setTab] = useState("chat");
  const [profile, setProfile] = useState(() => store.get("astralmood.profile"));
  const [chart, setChart] = useState(null);
  const [editing, setEditing] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [pending, setPending] = useState(null);
  const [mode, setMode] = useState(null);
  const [panelOpen, setPanelOpen] = useState(false);

  useEffect(() => { api.health().then((h) => setMode(h.mode)).catch(() => {}); }, []);
  useEffect(() => {
    if (profile && !chart) api.chart(profile).then(setChart).catch(() => {});
  }, [profile]); // eslint-disable-line react-hooks/exhaustive-deps

  async function saveProfile(p) {
    setBusy(true); setError("");
    try {
      const c = await api.chart(p);
      setChart(c); setProfile(p); store.set("astralmood.profile", p);
      setEditing(false); setPanelOpen(false);
    } catch (e) { setError(e.message); } finally { setBusy(false); }
  }

  function ask(q) { setPending(q); setTab("chat"); }
  function edit() { setEditing(true); setPanelOpen(true); }

  return (
    <div className="app">
      <header className="top">
        <a className="brand" href="/" aria-label="AstralMood, início">
          <svg viewBox="0 0 64 64" width="30" height="30" aria-hidden="true">
            <circle cx="32" cy="32" r="22" fill="none" stroke="currentColor" strokeWidth="2.5" />
            <circle cx="32" cy="32" r="12" fill="none" stroke="currentColor" strokeWidth="1.5" strokeDasharray="2 3" />
            <path d="M32 6v9M32 49v9M6 32h9M49 32h9" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" />
            <circle cx="42" cy="23" r="4" fill="#f3eee2" />
          </svg>
          <span>AstralMood</span>
        </a>
        <nav className="tabs" aria-label="Seções">
          {TABS.map(([id, label]) => (
            <button key={id} className={tab === id ? "on" : ""} aria-current={tab === id ? "page" : undefined}
              onClick={() => setTab(id)}>{label}</button>
          ))}
        </nav>
        <button className="btn ghost panel-toggle" aria-expanded={panelOpen} onClick={() => setPanelOpen((o) => !o)}>
          {profile ? "Seus dados" : "Informar nascimento"}
        </button>
      </header>

      <div className="layout">
        <aside className={`profile${panelOpen ? " open" : ""}`} aria-label="Seus dados de nascimento">
          {profile && chart && !editing ? (
            <div className="profile-card">
              <ChartWheel chart={chart} compact size={232} />
              <h2>{profile.name || "Você"}</h2>
              <p className="muted small">{formatInput(chart)}</p>
              <ul className="trio">
                {["sun", "moon", "asc"].map((k) => pt(chart, k)).filter(Boolean).map((p) => (
                  <li key={p.key}>
                    <span className="g" style={{ color: ELEMENT_COLOR[p.element] }}>{glyph(p.key === "asc" ? "↑" : p.glyph)}</span>
                    <span>{p.name}</span><b>{p.sign}</b>
                  </li>
                ))}
              </ul>
              <div className="profile-actions">
                <button className="btn ghost" onClick={() => { setTab("chart"); setPanelOpen(false); }}>Ver mapa completo</button>
                <button className="link" onClick={() => setEditing(true)}>Editar dados</button>
              </div>
            </div>
          ) : (
            <div className="profile-form">
              <h2>Seu nascimento</h2>
              <p className="muted small">Com data, hora e cidade, a AstralMood calcula o seu mapa e conversa sobre ele.
                Os dados ficam só neste navegador.</p>
              <BirthForm idPrefix="me" initial={profile} submitLabel="Calcular meu mapa" busy={busy} onSubmit={saveProfile} />
              {error && <p className="form-error" role="alert">{error}</p>}
              {profile && <button className="link" onClick={() => setEditing(false)}>Cancelar</button>}
            </div>
          )}
        </aside>

        <main className="main">
          {tab === "chat" && <Chat profile={profile} pending={pending} onPendingUsed={() => setPending(null)} mode={mode} />}
          {tab === "chart" && <ChartView chart={chart} onAsk={ask} onEdit={edit} />}
          {tab === "syn" && <SynastryView profile={profile} onAsk={ask} onEdit={edit} />}
          {tab === "sky" && <SkyView profile={profile} onAsk={ask} />}
          {tab === "tarot" && <TarotView profile={profile} />}
        </main>
      </div>
    </div>
  );
}
