import { ASPECT_COLOR, ELEMENT_COLOR, glyph } from "../astro.js";
import {
  POINTS, SIGNS, HOUSES, ASPECTS, RETRO_TEXT, synthesis, degreeNote, signFacts, orbNote,
} from "../meanings.js";

const NATURE_LABEL = { "harmônico": "harmônico", tenso: "tenso", neutro: "conjunção" };

/** Faixa "como ler": o que cada coluna da tabela quer dizer. */
export function ReadingKey() {
  return (
    <section className="reading-key" aria-labelledby="como-ler">
      <h3 id="como-ler">Como ler o seu mapa</h3>
      <div className="rk-grid">
        <div>
          <b>Ponto <span>o quê</span></b>
          <p>Os planetas e pontos do mapa. Cada um é uma parte de você: emoções, mente, afeto, ação…</p>
        </div>
        <div>
          <b>Signo <span>como</span></b>
          <p>Onde o ponto estava no zodíaco quando você nasceu. Dá o estilo, o jeito daquela energia.</p>
        </div>
        <div>
          <b>Casa <span>onde</span></b>
          <p>A área da vida em que isso acontece, de 1 a 12: carreira, amizades, lar, relacionamentos…</p>
        </div>
      </div>
    </section>
  );
}

/** Explicador: mostra o significado do ponto ou do aspecto escolhido. */
export default function ChartGuide({ chart, sel, onSelect, onAsk }) {
  const order = chart.points.map((p) => p.key);
  const content = sel.type === "aspect"
    ? <AspectGuide chart={chart} a={chart.aspects[sel.index]} onSelect={onSelect} onAsk={onAsk} />
    : <PointGuide chart={chart} p={chart.points.find((x) => x.key === sel.key) || chart.points[0]}
        order={order} onSelect={onSelect} onAsk={onAsk} />;
  return (
    <aside id="guia-mapa" className="guide" aria-live="polite">
      <div className="guide-card">{content}</div>
    </aside>
  );
}

function PointGuide({ chart, p, order, onSelect, onAsk }) {
  const P = POINTS[p.key] || {}, S = SIGNS[p.sign] || {}, H = HOUSES[p.house];
  const i = order.indexOf(p.key);
  const go = (d) => onSelect({ type: "point", key: order[(i + d + order.length) % order.length] });
  const showHouse = H && !["asc", "mc"].includes(p.key);
  const aspects = chart.aspects
    .map((a, index) => ({ ...a, index }))
    .filter((a) => a.a === p.key || a.b === p.key)
    .slice(0, 5);

  return (
    <>
      <div className="guide-head">
        <span className="guide-glyph" style={{ color: ELEMENT_COLOR[p.element] }}>{glyph(p.glyph === "AC" ? "↑" : p.glyph)}</span>
        <div>
          <h4>{p.name} em {p.sign}</h4>
          <p className="muted small">{p.label}{p.house ? ` · casa ${p.house}` : ""}{p.retrograde ? " · retrógrado" : ""}</p>
        </div>
        <div className="guide-nav">
          <button aria-label="Ponto anterior" onClick={() => go(-1)}>‹</button>
          <button aria-label="Próximo ponto" onClick={() => go(1)}>›</button>
        </div>
      </div>

      <p className="guide-synth">{synthesis(p)}</p>

      <dl className="guide-parts">
        <div>
          <dt><span className="k">o quê</span> {p.name}</dt>
          <dd>{P.text}</dd>
        </div>
        <div>
          <dt><span className="k">como</span> {p.sign}</dt>
          <dd>{S.text} {signFacts(p)}</dd>
        </div>
        {showHouse && (
          <div>
            <dt><span className="k">onde</span> Casa {p.house}</dt>
            <dd>{H.text}</dd>
          </div>
        )}
      </dl>

      <p className="guide-note"><b>Grau.</b> {degreeNote(p)}</p>
      {p.retrograde && <p className="guide-note">{RETRO_TEXT}</p>}

      {aspects.length > 0 && (
        <>
          <p className="guide-sub">Conversa com outros pontos</p>
          <div className="guide-chips">
            {aspects.map((a) => (
              <button key={a.index} className="chip" onClick={() => onSelect({ type: "aspect", index: a.index })}>
                <span className="dot" style={{ background: ASPECT_COLOR[a.nature] }} aria-hidden="true" />
                {a.aspect} com {a.a === p.key ? a.b_name : a.a_name}
              </button>
            ))}
          </div>
        </>
      )}

      <button className="btn ghost guide-ask"
        onClick={() => onAsk(`O que significa ter ${p.name} em ${p.sign}${showHouse ? ` na casa ${p.house}` : ""} no meu mapa?`)}>
        Pedir à IA uma leitura de {p.name} em {p.sign}
      </button>
    </>
  );
}

function AspectGuide({ chart, a, onSelect, onAsk }) {
  if (!a) return null;
  const A = chart.points.find((p) => p.key === a.a), B = chart.points.find((p) => p.key === a.b);
  const info = ASPECTS[a.aspect] || {};
  const theme = (p) => POINTS[p?.key]?.theme || p?.name;
  return (
    <>
      <div className="guide-head">
        <span className="guide-glyph" style={{ color: ASPECT_COLOR[a.nature] }}>{glyph(a.glyph)}</span>
        <div>
          <h4>{a.a_name} {a.aspect} {a.b_name}</h4>
          <p className="muted small">
            {info.angle}° entre os dois · orbe {a.orb.toFixed(1).replace(".", ",")}° ·{" "}
            <span style={{ color: ASPECT_COLOR[a.nature] }}>{NATURE_LABEL[a.nature]}</span>
          </p>
        </div>
      </div>

      <p className="guide-synth">
        Liga {theme(A)} ({A?.sign}) {toArticle(theme(B))} ({B?.sign}).
      </p>

      <dl className="guide-parts">
        <div>
          <dt><span className="k">aspecto</span> {a.aspect}</dt>
          <dd>{info.text}</dd>
        </div>
        <div>
          <dt><span className="k">orbe</span> {a.orb.toFixed(1).replace(".", ",")}°</dt>
          <dd>A orbe é quanto o ângulo foge do exato. {orbNote(a.orb)}</dd>
        </div>
      </dl>

      <p className="guide-sub">Ver cada ponto</p>
      <div className="guide-chips">
        {[A, B].filter(Boolean).map((p) => (
          <button key={p.key} className="chip" onClick={() => onSelect({ type: "point", key: p.key })}>
            {glyph(p.glyph === "AC" ? "↑" : p.glyph)} {p.name} em {p.sign}
          </button>
        ))}
      </div>

      <button className="btn ghost guide-ask"
        onClick={() => onAsk(`O que significa ${a.a_name} em ${a.aspect} com ${a.b_name} no meu mapa?`)}>
        Pedir à IA uma leitura deste aspecto
      </button>
    </>
  );
}

// "a" + artigo: "a sua" vira "à sua", "o seu" vira "ao seu"
function toArticle(t = "") {
  const m = t.match(/^(as|os|a|o) (.*)$/);
  if (!m) return `a ${t}`;
  return `${{ a: "à", o: "ao", as: "às", os: "aos" }[m[1]]} ${m[2]}`;
}
