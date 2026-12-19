import { useState } from "react";
import { api } from "../api.js";
import Markdown from "./Markdown.jsx";
import TarotCard from "./TarotCard.jsx";

const SPREADS = [
  { id: "uma", name: "Uma carta", hint: "Uma mensagem ou conselho para agora." },
  { id: "tres", name: "Três cartas", hint: "Passado, presente e caminho." },
  { id: "cruz", name: "Cruz", hint: "Situação, desafio, raiz, conselho e tendência." },
];

export default function TarotView({ profile }) {
  const [spread, setSpread] = useState("tres");
  const [question, setQuestion] = useState("");
  const [reversals, setReversals] = useState(true);
  const [draw, setDraw] = useState(null);
  const [shown, setShown] = useState([]);
  const [reading, setReading] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function shuffle() {
    setError(""); setReading(null); setBusy(true);
    try {
      const d = await api.tarotDraw(spread, reversals);
      setDraw({ ...d, question: question.trim() });
      setShown(d.cards.map(() => false));
    } catch (e) { setError(e.message); } finally { setBusy(false); }
  }

  async function interpret() {
    setError(""); setBusy(true);
    try {
      const r = await api.tarotRead(draw.spread.id, draw.cards, draw.question, profile);
      setReading(r.reading);
    } catch (e) { setError(e.message); } finally { setBusy(false); }
  }

  const allShown = shown.length > 0 && shown.every(Boolean);
  return (
    <section className="tarot-view">
      <header className="view-head">
        <div>
          <h2>Tarô</h2>
          <p className="muted">Faça uma pergunta ou deixe em branco para uma leitura do momento. As cartas são embaralhadas de verdade a cada tiragem.</p>
        </div>
      </header>

      <div className="tarot-controls">
        <div className="segmented" role="radiogroup" aria-label="Tiragem">
          {SPREADS.map((s) => (
            <button key={s.id} role="radio" aria-checked={spread === s.id} className={spread === s.id ? "on" : ""}
              onClick={() => setSpread(s.id)}>{s.name}</button>
          ))}
        </div>
        <p className="muted small">{SPREADS.find((s) => s.id === spread).hint}</p>
        <label htmlFor="tq" className="sr-only">Sua pergunta (opcional)</label>
        <textarea id="tq" rows={2} maxLength={500} value={question} onChange={(e) => setQuestion(e.target.value)}
          placeholder="Sua pergunta (opcional). Ex.: o que preciso entender sobre meu trabalho agora?" />
        <div className="tarot-actions">
          <label className="check">
            <input type="checkbox" checked={reversals} onChange={(e) => setReversals(e.target.checked)} />
            Incluir cartas invertidas
          </label>
          <button className="btn" onClick={shuffle} disabled={busy}>
            {draw ? "Embaralhar de novo" : "Embaralhar e tirar"}
          </button>
        </div>
      </div>

      {error && <p className="form-error" role="alert">{error}</p>}

      {draw && (
        <>
          {draw.question && <p className="tarot-q">“{draw.question}”</p>}
          <div className={`spread spread-${draw.spread.id}`}>
            {draw.cards.map((c, i) => (
              <figure key={c.id} className="slot">
                <figcaption className="slot-pos">{c.position}</figcaption>
                <TarotCard card={c} revealed={shown[i]}
                  onReveal={() => setShown((s) => s.map((v, j) => (j === i ? true : v)))} />
                {shown[i] && (
                  <div className="slot-info">
                    <b>{c.name}</b>{c.reversed && <span className="tag warm">invertida</span>}
                    <span className="muted small">{c.keywords}</span>
                  </div>
                )}
              </figure>
            ))}
          </div>
          <div className="tarot-next">
            {!allShown ? (
              <button className="link" onClick={() => setShown((s) => s.map(() => true))}>
                Clique nas cartas para virar, ou revele todas
              </button>
            ) : !reading && (
              <button className="btn" onClick={interpret} disabled={busy}>
                {busy ? "Lendo as cartas…" : "Interpretar tiragem"}
              </button>
            )}
          </div>
          {reading && (
            <article className="reading">
              <span className="msg-mark" aria-hidden="true">✦</span>
              <div className="msg-body"><Markdown text={reading} /></div>
            </article>
          )}
        </>
      )}
      <p className="fineprint">O tarô é uma ferramenta simbólica de reflexão, não de previsão. Para saúde, dinheiro ou questões legais, procure um profissional.</p>
    </section>
  );
}
