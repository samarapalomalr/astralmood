import { useState } from "react";
import ChartWheel from "./ChartWheel.jsx";
import ChartGuide, { ReadingKey } from "./ChartGuide.jsx";
import { ELEMENT_COLOR, ELEMENT_LABEL, ASPECT_COLOR, glyph, pt } from "../astro.js";
import { ELEMENTS, MODALITIES } from "../meanings.js";

export default function ChartView({ chart, onAsk, onEdit }) {
  // o que está aberto no explicador: um ponto do mapa ou um aspecto
  const [sel, setSel] = useState({ type: "point", key: "sun" });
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
        <div className="wheel-wrap">
          <ChartWheel chart={chart} selected={sel.type === "point" ? sel.key
            : [chart.aspects[sel.index]?.a, chart.aspects[sel.index]?.b]}
            onSelect={(key) => { setSel({ type: "point", key }); scrollToGuide(); }} />
          <p className="muted small wheel-hint">Clique num planeta da roda ou numa linha da tabela para ver o que ele significa.</p>
        </div>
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
          <details className="explain">
            <summary>O que são elementos e modalidades?</summary>
            <p>Cada signo pertence a um elemento, que mostra o temperamento, e a uma modalidade, que mostra o jeito de agir.
              A barra conta quantos pontos do seu mapa caem em cada elemento.</p>
            <ul>
              {Object.entries(ELEMENTS).map(([k, t]) => <li key={k} className={chart.balance.dominant_elements.includes(k) ? "on" : ""}>{t}</li>)}
            </ul>
            <ul>
              {Object.entries(MODALITIES).map(([k, t]) => <li key={k} className={chart.balance.dominant_modalities.includes(k) ? "on" : ""}>{t}</li>)}
            </ul>
          </details>
        </div>
      </div>

      <ReadingKey />

      <div className="tables">
        <div className="t-positions">
          <h3>Posições</h3>
          <table className="positions">
            <thead><tr>
              <th scope="col">Ponto <span className="th-hint">o quê</span></th>
              <th scope="col">Signo e grau <span className="th-hint">como</span></th>
              <th scope="col">Casa <span className="th-hint">onde</span></th>
            </tr></thead>
            <tbody>
              {chart.points.map((p) => {
                const on = sel.type === "point" && sel.key === p.key;
                return (
                  <tr key={p.key} className={on ? "on" : ""} tabIndex={0} aria-selected={on}
                    onClick={() => { setSel({ type: "point", key: p.key }); scrollToGuide(); }}
                    onKeyDown={(e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); setSel({ type: "point", key: p.key }); scrollToGuide(); } }}>
                    <td><span className="g">{glyph(p.glyph)}</span> {p.name}</td>
                    <td>{p.label}{p.retrograde && <abbr title="retrógrado" className="retro"> ℞</abbr>}</td>
                    <td>{p.house ?? "—"}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
        <ChartGuide chart={chart} sel={sel} onSelect={setSel} onAsk={onAsk} />
        <div className="t-aspects">
          <h3>Aspectos mais exatos</h3>
          <p className="muted small">Aspectos são ângulos entre dois pontos do mapa. Mostram como essas energias conversam entre si.</p>
          <ul className="aspects">
            {chart.aspects.slice(0, 12).map((a, i) => {
              const on = sel.type === "aspect" && sel.index === i;
              return (
                <li key={i}>
                  <button className={on ? "on" : ""} aria-pressed={on}
                    onClick={() => { setSel({ type: "aspect", index: i }); scrollToGuide(); }}>
                    <span className="dot" style={{ background: ASPECT_COLOR[a.nature] }} aria-hidden="true" />
                    {a.a_name} <b>{a.aspect}</b> {a.b_name}
                    <span className="muted"> orbe {a.orb.toFixed(1).replace(".", ",")}°</span>
                  </button>
                </li>
              );
            })}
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

// No celular o explicador fica abaixo da tabela: rola até ele ao escolher algo.
function scrollToGuide() {
  if (window.matchMedia("(max-width: 1100px)").matches) {
    document.getElementById("guia-mapa")?.scrollIntoView({ behavior: "smooth", block: "start" });
  }
}

export function formatInput(chart) {
  const i = chart.input || {};
  const [y, m, d] = (i.date || "").split("-");
  return `${d}/${m}/${y}${i.time ? ` às ${i.time}` : ", hora desconhecida"}${chart.place ? `, ${chart.place}` : ""}`;
}
