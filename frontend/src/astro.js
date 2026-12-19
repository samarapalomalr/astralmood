// Dados de apresentação compartilhados pelos componentes
export const SIGNS = [
  ["Áries", "♈", "fogo"], ["Touro", "♉", "terra"], ["Gêmeos", "♊", "ar"], ["Câncer", "♋", "água"],
  ["Leão", "♌", "fogo"], ["Virgem", "♍", "terra"], ["Libra", "♎", "ar"], ["Escorpião", "♏", "água"],
  ["Sagitário", "♐", "fogo"], ["Capricórnio", "♑", "terra"], ["Aquário", "♒", "ar"], ["Peixes", "♓", "água"],
];
export const ELEMENT_COLOR = { fogo: "#f0a77c", terra: "#a9c48f", ar: "#b9b1f0", "água": "#7fd0c6" };
export const ELEMENT_LABEL = { fogo: "Fogo", terra: "Terra", ar: "Ar", "água": "Água" };
export const ASPECT_COLOR = { "harmônico": "#7fd0c6", tenso: "#ee8fa8", neutro: "#e6c27a" };
// Sufixo que pede ao navegador o glifo em forma de texto (não emoji)
export const T = "\uFE0E";
export const glyph = (g) => (g && g.length <= 2 && g !== "AC" && g !== "MC" ? g + T : g);
export const signGlyph = (name) => (SIGNS.find((s) => s[0] === name)?.[1] || "") + T;
export const pt = (chart, key) => chart?.points?.find((p) => p.key === key);
