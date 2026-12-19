/** Lua desenhada pela fração iluminada (elongação Sol–Lua). */
export default function MoonIcon({ elongation, size = 64 }) {
  const r = 30;
  const k = Math.cos((elongation * Math.PI) / 180); // 1 = nova, -1 = cheia
  const waxing = elongation < 180;
  const rx = Math.abs(k) * r;
  // borda iluminada: semicírculo do lado do Sol + elipse do terminador
  const litRight = waxing;
  const outer = `M 0 ${-r} A ${r} ${r} 0 0 ${litRight ? 1 : 0} 0 ${r}`;
  const term = `A ${rx} ${r} 0 0 ${(k > 0) === litRight ? 0 : 1} 0 ${-r}`;
  return (
    <svg viewBox="-34 -34 68 68" width={size} height={size} aria-hidden="true">
      <circle r={r} fill="#2a2563" />
      <path d={`${outer} ${term} Z`} fill="#f3eee2" />
      <circle r={r} fill="none" stroke="#e6c27a" strokeOpacity="0.5" />
    </svg>
  );
}
