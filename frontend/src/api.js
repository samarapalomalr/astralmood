async function request(path, body) {
  const res = await fetch(`/api${path}`, body === undefined
    ? {}
    : { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  let data = null;
  try { data = await res.json(); } catch { /* resposta sem JSON */ }
  if (!res.ok) {
    const detail = data?.detail;
    const msg = typeof detail === "string" ? detail
      : Array.isArray(detail) ? "Confira os dados: algum campo está vazio ou num formato inválido."
      : "O servidor não respondeu. Ele pode estar acordando; tente de novo em alguns segundos.";
    throw new Error(msg);
  }
  return data;
}

export const api = {
  health: () => request("/health"),
  cities: (q) => request(`/cities?q=${encodeURIComponent(q)}`),
  chart: (birth) => request("/chart", birth),
  synastry: (a, b) => request("/synastry", { a, b }),
  sky: (profile) => request("/sky", { profile: profile || null }),
  chat: (message, history, profile) => request("/chat", { message, history, profile: profile || null }),
  tarotDraw: (spread, reversals) => request("/tarot/draw", { spread, reversals }),
  tarotRead: (spread, cards, question, profile) => request("/tarot/read", {
    spread, cards: cards.map((c) => ({ id: c.id, reversed: c.reversed })), question: question || null,
    profile: profile || null,
  }),
};

// localStorage pode não existir ou falhar (modo privado, iframes)
export const store = {
  get(key, fallback = null) {
    try { const v = localStorage.getItem(key); return v ? JSON.parse(v) : fallback; } catch { return fallback; }
  },
  set(key, value) {
    try { localStorage.setItem(key, JSON.stringify(value)); } catch { /* ignora */ }
  },
};
