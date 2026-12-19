// Cartas desenhadas para o AstralMood (arte original em SVG, sem imagens de baralhos existentes).
const ROMAN = ["0", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII",
  "XIV", "XV", "XVI", "XVII", "XVIII", "XIX", "XX", "XXI"];
const SUIT_COLOR = { copas: "#7fd0c6", paus: "#f0a77c", espadas: "#b9b1f0", ouros: "#a9c48f" };
const RANK_SHORT = { "Ás": "Ás", Valete: "Valete", Cavaleiro: "Cavaleiro", Rainha: "Rainha", Rei: "Rei" };

function SuitIcon({ suit, color }) {
  const s = { fill: "none", stroke: color, strokeWidth: 2.6, strokeLinecap: "round", strokeLinejoin: "round" };
  if (suit === "copas") {
    return (<g {...s}><path d="M-16 -16 H16 C16 4 7 11 0 11 C-7 11 -16 4 -16 -16 Z" /><path d="M0 11 V20 M-10 22 H10" /></g>);
  }
  if (suit === "paus") {
    return (<g {...s}><path d="M-11 21 L11 -21" /><path d="M5 -9 l7 -3 M-1 3 l-7 3 M2 -3 l7 -1" /><circle cx="11" cy="-21" r="2.5" fill={color} /></g>);
  }
  if (suit === "espadas") {
    return (<g {...s}><path d="M0 -23 L4 -14 V9 H-4 V-14 Z" /><path d="M-11 9 H11 M0 9 V20" /><circle cx="0" cy="22" r="2.5" fill={color} /></g>);
  }
  const pts = Array.from({ length: 5 }, (_, i) => {
    const a = (-90 + i * 144) * Math.PI / 180;
    return `${(11 * Math.cos(a)).toFixed(2)},${(11 * Math.sin(a)).toFixed(2)}`;
  }).join(" ");
  return (<g {...s}><circle r="18" /><polygon points={pts} strokeWidth="2" /></g>);
}

export function CardBack() {
  const rays = Array.from({ length: 16 }, (_, i) => i * 22.5);
  return (
    <svg viewBox="0 0 120 200" className="tcard-svg" aria-hidden="true">
      <rect x="1" y="1" width="118" height="198" rx="10" fill="#1a1744" stroke="#e6c27a" strokeWidth="1.5" />
      <rect x="8" y="8" width="104" height="184" rx="6" fill="none" stroke="#e6c27a" strokeOpacity="0.4" />
      <g transform="translate(60 100)" stroke="#e6c27a" strokeOpacity="0.55">
        {rays.map((r) => <line key={r} x1="0" y1="-16" x2="0" y2={r % 45 ? -26 : -38} transform={`rotate(${r})`} />)}
        <circle r="12" fill="none" />
        <circle r="44" fill="none" strokeDasharray="2 4" />
      </g>
      <circle cx="60" cy="100" r="4" fill="#e6c27a" />
      {[[30, 34], [90, 34], [30, 166], [90, 166]].map(([x, y]) => <circle key={x + "" + y} cx={x} cy={y} r="1.6" fill="#f3eee2" />)}
    </svg>
  );
}

export function CardFace({ card }) {
  const major = card.arcana === "maior";
  const color = major ? "#e6c27a" : SUIT_COLOR[card.suit];
  const top = major ? ROMAN[card.number] : (RANK_SHORT[card.rank] || card.number);
  const label = major ? card.name.replace(/^(O|A|Os|As) /, "") : card.suit[0].toUpperCase() + card.suit.slice(1);
  return (
    <svg viewBox="0 0 120 200" className="tcard-svg" role="img" aria-label={card.name + (card.reversed ? ", invertida" : "")}>
      <g transform={card.reversed ? "rotate(180 60 100)" : undefined}>
        <rect x="1" y="1" width="118" height="198" rx="10" fill="#211d52" stroke={color} strokeWidth="1.5" />
        <rect x="8" y="8" width="104" height="184" rx="6" fill="none" stroke={color} strokeOpacity="0.35" />
        <text x="60" y="30" className="tcard-top" fill={color}>{top}</text>
        <g transform="translate(60 100)">
          <circle r="34" fill="none" stroke={color} strokeOpacity="0.3" />
          {major
            ? <text className="tcard-glyph" fill={color} dy="1">{card.glyph + "\uFE0E"}</text>
            : <SuitIcon suit={card.suit} color={color} />}
        </g>
        <text x="60" y="172" className="tcard-name" fill="#f3eee2">{label}</text>
      </g>
    </svg>
  );
}

/** Carta que vira ao clicar (ou já virada, se revealed).
 * A virada é uma animação 2D (scaleX): transformações 3D com backface-visibility deixavam
 * o verso da carta "fantasma" na tela em alguns navegadores (Firefox). */
export default function TarotCard({ card, revealed, onReveal, small = false }) {
  const flip = () => { if (!revealed && onReveal) onReveal(); };
  return (
    <div className={`tcard${revealed ? " up" : ""}${small ? " small" : ""}`}
      role={revealed ? "img" : "button"} tabIndex={revealed ? -1 : 0}
      aria-label={revealed ? card.name + (card.reversed ? ", invertida" : "") : "Virar carta"}
      onClick={flip}
      onKeyDown={(e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); flip(); } }}>
      {revealed
        ? <div className="tcard-face" key="front"><CardFace card={card} /></div>
        : <div className="tcard-face" key="back"><CardBack /></div>}
    </div>
  );
}
