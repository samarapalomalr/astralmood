import { useState } from "react";
import { SIGNS, ELEMENT_COLOR, ASPECT_COLOR, glyph } from "../astro.js";

const R_OUT = 292, R_SIGN = 250, R_PLANET = 212, R_HOUSE = 104, R_IN = 92;

/** Roda do mapa: Ascendente à esquerda, zodíaco no sentido anti-horário, como nos mapas impressos. */
export default function ChartWheel({ chart, outer = null, size = 560, compact = false, selected = null, onSelect = null }) {
  const [hover, setHover] = useState(null);
  if (!chart) return null;
  const asc = chart.points.find((p) => p.key === "asc")?.lon ?? 0;
  const ang = (lon) => ((180 + lon - asc) * Math.PI) / 180;
  const xy = (lon, r) => [r * Math.cos(ang(lon)), -r * Math.sin(ang(lon))];

  const bodies = chart.points.filter((p) => !["asc", "mc"].includes(p.key));
  const placed = spread(bodies, compact ? 9 : 7.5);
  const outerPlaced = outer ? spread(outer.points.filter((p) => !["asc", "mc"].includes(p.key)), 7.5) : [];
  const pos = Object.fromEntries(chart.points.map((p) => [p.key, p.lon]));
  const aspects = (chart.aspects || []).filter(
    (a) => a.nature !== "neutro" && a.orb <= 6 && pos[a.a] !== undefined && pos[a.b] !== undefined
      && a.a !== "node" && a.b !== "node",
  );
  const chosen = selected == null ? [] : [].concat(selected);
  const active = hover ? new Set([hover]) : chosen.length ? new Set(chosen) : null;
  // com um aspecto escolhido, só a linha dele fica acesa
  const pair = !hover && chosen.length === 2 ? chosen : null;

  return (
    <svg className="wheel" viewBox="-300 -300 600 600" width={size} height={size} role="img"
      aria-label={`Roda do mapa astral${chart.name ? " de " + chart.name : ""}`}>
      <circle r={R_OUT} className="wheel-rim" />
      <circle r={R_SIGN} className="wheel-line" />
      <circle r={R_HOUSE} className="wheel-line faint" />
      <circle r={R_IN} className="wheel-core" />

      {/* faixa dos signos */}
      {SIGNS.map(([name, g, el], i) => {
        const [x1, y1] = xy(i * 30, R_SIGN), [x2, y2] = xy(i * 30, R_OUT);
        const [gx, gy] = xy(i * 30 + 15, (R_SIGN + R_OUT) / 2);
        return (
          <g key={name}>
            <line x1={x1} y1={y1} x2={x2} y2={y2} className="wheel-line" />
            <text x={gx} y={gy} className="sign-glyph" fill={ELEMENT_COLOR[el]}>{glyph(g)}<title>{name}</title></text>
          </g>
        );
      })}
      {!compact && Array.from({ length: 72 }, (_, i) => {
        const [x1, y1] = xy(i * 5, R_SIGN), [x2, y2] = xy(i * 5, R_SIGN + (i % 2 ? 5 : 9));
        return <line key={i} x1={x1} y1={y1} x2={x2} y2={y2} className="wheel-tick" />;
      })}

      {/* casas */}
      {chart.houses?.map((h) => {
        const angle = h.house === 1 || h.house === 10 || h.house === 4 || h.house === 7;
        const [x1, y1] = xy(h.lon, R_IN), [x2, y2] = xy(h.lon, angle ? R_OUT + 6 : R_SIGN);
        const next = chart.houses[h.house % 12].lon;
        const mid = h.lon + (((next - h.lon) % 360) + 360) % 360 / 2;
        const [nx, ny] = xy(mid, (R_HOUSE + R_IN) / 2 + 1);
        return (
          <g key={h.house}>
            <line x1={x1} y1={y1} x2={x2} y2={y2} className={angle ? "axis-line" : "house-line"} />
            {!compact && <text x={nx} y={ny} className="house-num">{h.house}</text>}
          </g>
        );
      })}
      {chart.houses && !compact && ["AC", "MC"].map((label, i) => {
        const lon = chart.houses[i === 0 ? 0 : 9].lon;
        const [x, y] = xy(lon, R_OUT + 16);
        return <text key={label} x={x} y={y} className="axis-label">{label}</text>;
      })}

      {/* aspectos */}
      {aspects.map((a, i) => {
        const [x1, y1] = xy(pos[a.a], R_IN), [x2, y2] = xy(pos[a.b], R_IN);
        const on = pair ? pair.includes(a.a) && pair.includes(a.b) : !active || active.has(a.a) || active.has(a.b);
        return (
          <line key={i} x1={x1} y1={y1} x2={x2} y2={y2} stroke={ASPECT_COLOR[a.nature]}
            strokeWidth={a.orb < 2 ? 1.6 : 1} opacity={on ? 0.85 : 0.08}
            strokeDasharray={a.aspect === "sextil" || a.aspect === "quadratura" ? "4 3" : undefined} />
        );
      })}

      {/* planetas (anel interno) */}
      {placed.map((p) => <Planet key={p.key} p={p} xy={xy} r={outer ? R_PLANET - 48 : R_PLANET} compact={compact}
        dim={active && !active.has(p.key) ? (hover ? 0.3 : 0.55) : 0} on={chosen.includes(p.key)} onHover={setHover} onSelect={onSelect} />)}
      {/* segundo mapa (sinastria): anel externo da área das casas, em rosa */}
      {outerPlaced.map((p) => <Planet key={"o" + p.key} p={p} xy={xy} r={R_PLANET + 6} outer compact
        onHover={() => {}} />)}
    </svg>
  );
}

function Planet({ p, xy, r, compact, dim, on, onHover, onSelect, outer }) {
  const [tx, ty] = xy(p.lon, R_SIGN - 2);
  const [tx2, ty2] = xy(p.lon, R_SIGN - 9);
  const [gx, gy] = xy(p.shown, r);
  const deg = Math.floor(p.degree);
  return (
    <g className={`planet${outer ? " outer" : ""}${onSelect ? " clickable" : ""}${on ? " on" : ""}`} opacity={dim || 1}
      onClick={onSelect ? () => onSelect(p.key) : undefined}
      onKeyDown={onSelect ? (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); onSelect(p.key); } } : undefined}
      role={onSelect ? "button" : undefined}
      onMouseEnter={() => onHover(p.key)} onMouseLeave={() => onHover(null)}
      onFocus={() => onHover(p.key)} onBlur={() => onHover(null)} tabIndex={compact ? -1 : 0}>
      <line x1={tx} y1={ty} x2={tx2} y2={ty2} className="planet-tick" />
      {!outer && <circle cx={gx} cy={gy} r={compact ? 13 : 15} className="planet-disc" />}
      <text x={gx} y={gy} className="planet-glyph">{glyph(p.glyph)}</text>
      {!compact && !outer && (
        <text x={xy(p.shown, r - 27)[0]} y={xy(p.shown, r - 27)[1]} className="planet-deg">
          {deg}°{p.retrograde ? " ℞" : ""}
        </text>
      )}
      <title>{`${p.name}: ${p.label}${p.house ? `, casa ${p.house}` : ""}${p.retrograde ? " (retrógrado)" : ""}`}</title>
    </g>
  );
}

/** Afasta glifos muito próximos sem perder a ordem no zodíaco. */
function spread(points, minGap) {
  const items = points.map((p) => ({ ...p, shown: p.lon })).sort((a, b) => a.lon - b.lon);
  for (let iter = 0; iter < 60; iter++) {
    let moved = false;
    for (let i = 0; i < items.length; i++) {
      const a = items[i], b = items[(i + 1) % items.length];
      const gap = b.shown - a.shown + (i === items.length - 1 ? 360 : 0);
      if (items.length > 1 && gap < minGap) {
        const push = (minGap - gap) / 2;
        a.shown -= push; b.shown += push; moved = true;
      }
    }
    if (!moved) break;
  }
  return items;
}
