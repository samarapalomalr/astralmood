import ChartWheel from "./ChartWheel.jsx";
import { ELEMENT_COLOR, ELEMENT_LABEL, ASPECT_COLOR, glyph, pt } from "../astro.js";

export default function ChartView({ chart, onAsk, onEdit }) {
  if (!chart) {
    return (
      <section className="empty-state">
        <h2>Seu mapa aparece aqui</h2>
        <p>Preencha data, hora e cidade de nascimento no painel de dados para calcular.</p>
        <button className="btn" onClick={onEdit}>Preencher meus dados</button>
      </section>
    );
  }
  const big3 = ["sun", "moon", "asc"].map((k) => pt(chart, k)).filter(Boolean);
  const total = Object.values(chart.balance.elements).reduce((a, b) => a + b, 0);
  return (
    <section className="chart-view">
      <header className="view-head">
        <div>
          <h2>{chart.name ? `Mapa de ${chart.name}` : "Seu mapa natal"}</h2>
          <p className="muted">
            {formatInput(chart)}{chart.house_system ? `. Casas ${chart.house_system}.` : "."}
          </p>
        </div>
        <button className="btn ghost" onClick={() => onAsk("Faz uma leitura geral do meu mapa natal")}>
          Pedir uma leitura
        </button>
      </header>

      <div className="chart-grid">
        <div className="wheel-wrap"><ChartWheel chart={chart} /></div>
        <div className="chart-side">
          <div className="big3">
            {big3.map((p) => (
              <button key={p.key} className="big3-item" onClick={() => onAsk(`O que significa ter ${p.name} em ${p.sign}${p.house && p.key !== "asc" ? ` na casa ${p.house}` : ""}?`)}>
                <span className="g" style={{ color: ELEMENT_COLOR[p.element] }}>{glyph(p.glyph === "AC" ? "↑" : p.glyph)}</span>
                <span className="t">{p.name}</span>
                <span className="v">{p.sign}</span>
              </button>
            ))}
          </div>

          <h3>Elementos</h3>
          <div className="bars">
            {Object.entries(chart.balance.elements).map(([el, v]) => (
              <div key={el} className="bar">
                <span>{ELEMENT_LABEL[el]}</span>
                <div className="track"><i style={{ width: `${(100 * v) / total}%`, background: ELEMENT_COLOR[el] }} /></div>
                <b>{v}</b>
              </div>
            ))}
          </div>
          <p className="muted small">
            Sol, Lua e Ascendente contam em dobro.{" "}
            {chart.balance.dominant_elements.length > 1
              ? `Empate entre ${chart.balance.dominant_elements.join(" e ")}`
              : `Predomina ${chart.balance.dominant_element}`}
            , com ênfase {chart.balance.dominant_modalities.length > 1
              ? chart.balance.dominant_modalities.map((m) => (m === "fixo" ? "fixa" : m)).join(" e ")
              : chart.balance.dominant_modality === "fixo" ? "fixa" : chart.balance.dominant_modality}.
          </p>
        </div>
      </div>

      <div className="tables">
        <div>
          <h3>Posições</h3>
          <table className="positions">
            <thead><tr><th scope="col">Ponto</th><th scope="col">Signo e grau</th><th scope="col">Casa</th></tr></thead>
            <tbody>
              {chart.points.map((p) => (
                <tr key={p.key}>
                  <td><span className="g">{glyph(p.glyph)}</span> {p.name}</td>
                  <td>{p.label}{p.retrograde && <abbr title="retrógrado" className="retro"> ℞</abbr>}</td>
                  <td>{p.house ?? "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <div>
          <h3>Aspectos mais exatos</h3>
          <ul className="aspects">
            {chart.aspects.slice(0, 12).map((a, i) => (
              <li key={i}>
                <span className="dot" style={{ background: ASPECT_COLOR[a.nature] }} aria-hidden="true" />
                {a.a_name} <b>{a.aspect}</b> {a.b_name}
                <span className="muted"> orbe {a.orb.toFixed(1).replace(".", ",")}°</span>
              </li>
            ))}
          </ul>
          <p className="legend">
            <span><i style={{ background: ASPECT_COLOR["harmônico"] }} /> harmônico</span>
            <span><i style={{ background: ASPECT_COLOR.tenso }} /> tenso</span>
            <span><i style={{ background: ASPECT_COLOR.neutro }} /> conjunção</span>
          </p>
        </div>
      </div>
    </section>
  );
}

export function formatInput(chart) {
  const i = chart.input || {};
  const [y, m, d] = (i.date || "").split("-");
  return `${d}/${m}/${y}${i.time ? ` às ${i.time}` : ", hora desconhecida"}${chart.place ? `, ${chart.place}` : ""}`;
}
