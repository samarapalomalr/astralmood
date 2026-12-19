import { useEffect, useRef, useState } from "react";
import { api, store } from "../api.js";
import Markdown from "./Markdown.jsx";
import TarotCard from "./TarotCard.jsx";

const SUGGESTIONS_WITH_PROFILE = [
  "Me explica o trio Sol, Lua e Ascendente do meu mapa",
  "O que o céu de agora está ativando no meu mapa?",
  "Qual é o meu elemento dominante e o que isso diz?",
  "Tira três cartas de tarô sobre o meu momento",
];
const SUGGESTIONS = [
  "O que significa ter Lua em Escorpião?",
  "Como está o céu hoje?",
  "Qual a diferença entre signo solar e ascendente?",
  "Tira uma carta de tarô pra mim",
];

export default function Chat({ profile, pending, onPendingUsed, mode }) {
  const [messages, setMessages] = useState(() => store.get("astralmood.chat", []));
  const [text, setText] = useState("");
  const [busy, setBusy] = useState(false);
  const endRef = useRef();
  const inputRef = useRef();

  useEffect(() => { store.set("astralmood.chat", messages.slice(-30)); }, [messages]);
  useEffect(() => { endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" }); }, [messages, busy]);
  useEffect(() => {
    if (pending) { send(pending); onPendingUsed(); }
  }, [pending]); // eslint-disable-line react-hooks/exhaustive-deps

  async function send(msg) {
    const q = (msg ?? text).trim();
    if (!q || busy) return;
    const history = messages.filter((m) => !m.error).map((m) => ({ role: m.role, text: m.text }));
    setMessages((m) => [...m, { role: "user", text: q }]);
    setText("");
    setBusy(true);
    try {
      const r = await api.chat(q, history, profile);
      setMessages((m) => [...m, { role: "assistant", text: r.reply, tools: r.tools, sources: r.sources, cards: r.cards }]);
    } catch (e) {
      setMessages((m) => [...m, { role: "assistant", text: e.message, error: true }]);
    } finally {
      setBusy(false);
      inputRef.current?.focus();
    }
  }

  const suggestions = profile ? SUGGESTIONS_WITH_PROFILE : SUGGESTIONS;
  return (
    <section className="chat" aria-label="Conversa com a AstralMood">
      <div className="chat-scroll">
        {messages.length === 0 && (
          <div className="chat-empty">
            <h2>Pergunte ao céu</h2>
            <p>
              Signos, casas, aspectos, compatibilidade ou o que os planetas estão fazendo agora.
              {profile ? " Seu mapa já está calculado, então posso falar dele também."
                : " Preencha seus dados ao lado para leituras sobre o seu próprio mapa."}
            </p>
            <div className="chips">
              {suggestions.map((s) => <button key={s} className="chip" onClick={() => send(s)}>{s}</button>)}
            </div>
          </div>
        )}
        {messages.map((m, i) => (
          <article key={i} className={`msg ${m.role}${m.error ? " error" : ""}`}>
            {m.role === "assistant" && <span className="msg-mark" aria-hidden="true">✦</span>}
            <div className="msg-body">
              {m.tools?.length > 0 && (
                <p className="msg-tools">{m.tools.map((t) => t.label).join("  ·  ")}</p>
              )}
              {m.cards?.length > 0 && (
                <div className="msg-cards">
                  {m.cards.map((c) => (
                    <figure key={c.id}>
                      <TarotCard card={c} revealed small />
                      <figcaption>{c.position}</figcaption>
                    </figure>
                  ))}
                </div>
              )}
              {m.role === "assistant" ? <Markdown text={m.text} /> : <p>{m.text}</p>}
            </div>
          </article>
        ))}
        {busy && (
          <article className="msg assistant thinking" aria-live="polite">
            <span className="msg-mark" aria-hidden="true">✦</span>
            <div className="msg-body"><p>Consultando as estrelas<span className="dots" /></p></div>
          </article>
        )}
        <div ref={endRef} />
      </div>
      <form className="composer" onSubmit={(e) => { e.preventDefault(); send(); }}>
        <label htmlFor="q" className="sr-only">Sua pergunta</label>
        <textarea id="q" ref={inputRef} rows={1} value={text} maxLength={2000}
          placeholder="Escreva sua pergunta…" onChange={(e) => setText(e.target.value)}
          onKeyDown={(e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); send(); } }} />
        <button className="btn send" disabled={busy || !text.trim()}>Enviar</button>
      </form>
      <p className="fineprint">
        {mode === "demo" ? "Modo demonstração (sem chave do Gemini): respostas montadas a partir da base de conhecimento. "
          : "Respostas geradas por IA (Gemini), com posições calculadas por efemérides. "}
        Astrologia é uma linguagem simbólica: use para refletir, não para decidir.
        {messages.length > 0 && <button className="link" onClick={() => setMessages([])}>Limpar conversa</button>}
      </p>
    </section>
  );
}
