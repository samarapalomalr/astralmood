// Textos do explicador do mapa: o que cada ponto, signo, casa e aspecto significa.
// Planeta = o quê (a energia) · Signo = como (o estilo) · Casa = onde (a área da vida)

export const POINTS = {
  sun: {
    theme: "a sua identidade",
    what: "Sua identidade e o que te dá energia",
    text: "O Sol é o centro do mapa: mostra quem você é no essencial, o que te dá vitalidade e o que você quer construir na vida. É o signo que as pessoas chamam de \"meu signo\".",
  },
  moon: {
    theme: "as suas emoções", pl: true,
    what: "Suas emoções e o que te traz segurança",
    text: "A Lua fala do mundo emocional: como você reage por instinto, do que precisa para se sentir em casa e como cuida e gosta de ser cuidada.",
  },
  mercury: {
    theme: "o seu jeito de pensar e de falar",
    what: "Seu jeito de pensar e de se comunicar",
    text: "Mercúrio mostra como você raciocina, aprende, fala e escreve. É o estilo da sua mente no dia a dia.",
  },
  venus: {
    theme: "o seu jeito de amar",
    what: "Seu jeito de amar e o que você valoriza",
    text: "Vênus fala de afeto, prazer, beleza e valores: como você se relaciona, o que te atrai e o que te faz sentir bem.",
  },
  mars: {
    theme: "a sua forma de agir",
    what: "Sua ação, coragem e forma de lutar pelo que quer",
    text: "Marte é a energia de ação: como você toma iniciativa, enfrenta conflitos, compete e coloca a vontade em movimento.",
  },
  jupiter: {
    theme: "o seu crescimento",
    what: "Onde você cresce, confia e tem sorte",
    text: "Júpiter expande o que toca: mostra onde você encontra oportunidades, otimismo, fé e vontade de aprender mais.",
  },
  saturn: {
    theme: "o seu senso de responsabilidade",
    what: "Suas responsabilidades e lições de maturidade",
    text: "Saturno fala de limites, disciplina e tempo. Mostra onde a vida pede esforço e paciência, e onde você constrói algo sólido com os anos.",
  },
  uranus: {
    theme: "a sua vontade de liberdade",
    what: "Seu lado original e a vontade de liberdade",
    text: "Urano é a energia da mudança e da inovação. Como se move devagar, marca uma geração inteira; pessoalmente, mostra onde você quer fazer diferente.",
  },
  neptune: {
    theme: "a sua imaginação",
    what: "Sua imaginação, sensibilidade e ideais",
    text: "Netuno fala de sonhos, intuição, arte e espiritualidade. Também é geracional; no mapa pessoal mostra onde você idealiza e se inspira.",
  },
  pluto: {
    theme: "a sua força de transformação",
    what: "Sua força de transformação",
    text: "Plutão fala de intensidade, poder e renascimento: onde a vida pede mudanças profundas. É o planeta mais lento e o mais geracional.",
  },
  node: {
    theme: "o seu caminho de crescimento",
    what: "Seu caminho de crescimento",
    text: "O Nodo Norte não é um planeta: é um ponto calculado da órbita da Lua. Na astrologia, indica a direção de desenvolvimento, o que vale a pena aprender nesta vida.",
  },
  asc: {
    theme: "a primeira impressão que você causa",
    what: "Sua forma de se apresentar ao mundo",
    text: "O Ascendente é o signo que estava nascendo no horizonte leste na hora do seu nascimento. Mostra a primeira impressão que você causa, o seu jeito de começar as coisas e o corpo. É ele que define onde começa a casa 1.",
  },
  mc: {
    theme: "a sua vocação",
    what: "Sua vocação e imagem pública",
    text: "O Meio do Céu é o ponto mais alto do céu no seu nascimento. Fala de carreira, reputação e do que você quer realizar diante do mundo. Começa a casa 10.",
  },
};

export const SIGNS = {
  "Áries": { how: "de forma direta, corajosa e impulsiva", text: "Áries é o começo do zodíaco: iniciativa, pressa, coragem e vontade de ser a primeira." },
  "Touro": { how: "de forma calma, constante e sensorial", text: "Touro busca estabilidade, conforto e prazer concreto. Vai devagar, mas não desiste." },
  "Gêmeos": { how: "de forma curiosa, comunicativa e versátil", text: "Gêmeos quer saber de tudo: conversa, troca ideias, muda de assunto e aprende rápido." },
  "Câncer": { how: "de forma acolhedora, sensível e protetora", text: "Câncer vive pelas emoções e pelos laços: família, memória, cuidado e segurança." },
  "Leão": { how: "de forma generosa, expressiva e confiante", text: "Leão quer brilhar e criar: tem calor, orgulho, lealdade e gosto pelo palco." },
  "Virgem": { how: "de forma cuidadosa, analítica e prestativa", text: "Virgem observa os detalhes, organiza, melhora o que existe e gosta de ser útil." },
  "Libra": { how: "de forma diplomática, elegante e cooperativa", text: "Libra busca equilíbrio, beleza e parceria: pesa os dois lados e evita conflitos." },
  "Escorpião": { how: "de forma intensa, profunda e reservada", text: "Escorpião vai ao fundo das coisas: emoção forte, desconfiança, entrega total e transformação." },
  "Sagitário": { how: "de forma otimista, aventureira e franca", text: "Sagitário quer expandir: viagens, estudos, filosofia, liberdade e sinceridade." },
  "Capricórnio": { how: "de forma ambiciosa, prática e responsável", text: "Capricórnio constrói com paciência: metas de longo prazo, disciplina, estrutura e reconhecimento." },
  "Aquário": { how: "de forma original, independente e coletiva", text: "Aquário pensa no futuro e no grupo: ideias novas, liberdade, amizade e senso de justiça." },
  "Peixes": { how: "de forma intuitiva, empática e imaginativa", text: "Peixes sente o que está no ar: sensibilidade, compaixão, arte e um pé no mundo dos sonhos." },
};

export const HOUSES = {
  1: { where: "na identidade e no jeito de se mostrar", text: "Você mesma, corpo, aparência e iniciativa." },
  2: { where: "no dinheiro, nos recursos e na autoestima", text: "Recursos próprios, ganhos, talentos e o que você valoriza." },
  3: { where: "na comunicação, nos estudos e no dia a dia", text: "Conversa, escrita, aprendizado, irmãos, vizinhança e deslocamentos curtos." },
  4: { where: "no lar, na família e nas raízes", text: "Casa, família, infância, vida privada e base emocional." },
  5: { where: "na criatividade, no romance e no prazer", text: "O que você faz por amor e diversão: arte, namoro, jogos, filhos." },
  6: { where: "na rotina, no trabalho diário e na saúde", text: "Hábitos, tarefas, trabalho do dia a dia, cuidado com o corpo." },
  7: { where: "nas parcerias e nos relacionamentos", text: "Casamento, sociedades, contratos e o que você busca no outro." },
  8: { where: "na intimidade, nas crises e nas transformações", text: "Vínculos profundos, recursos compartilhados, perdas e renascimentos." },
  9: { where: "nos estudos superiores, nas viagens e na visão de mundo", text: "Universidade, viagens longas, filosofia, fé e outras culturas." },
  10: { where: "na carreira e na imagem pública", text: "Profissão, reputação, metas e reconhecimento." },
  11: { where: "nas amizades, nos grupos e nos projetos para o futuro", text: "Amigos, comunidades, redes, causas e sonhos coletivos." },
  12: { where: "no mundo interior, no inconsciente e no recolhimento", text: "O que fica nos bastidores: intuição, descanso, espiritualidade e medos." },
};

export const ASPECTS = {
  "conjunção": { angle: 0, text: "Os dois pontos estão juntos no céu e funcionam como uma só energia: se misturam e se intensificam." },
  "oposição": { angle: 180, text: "Os pontos estão em lados opostos do céu. Puxam para direções contrárias e pedem equilíbrio entre os dois." },
  "trígono": { angle: 120, text: "Ligação fluida entre pontos do mesmo elemento: um talento natural, que funciona quase sem esforço." },
  "quadratura": { angle: 90, text: "Ângulo de tensão: as energias se atritam e geram desconforto, mas também motivação para agir e crescer." },
  "sextil": { angle: 60, text: "Ligação harmoniosa e leve: uma oportunidade que aparece quando você faz a sua parte." },
};

export const ELEMENTS = {
  fogo: "Fogo: entusiasmo, ação e inspiração (Áries, Leão, Sagitário).",
  terra: "Terra: praticidade, constância e realismo (Touro, Virgem, Capricórnio).",
  ar: "Ar: ideias, comunicação e relações (Gêmeos, Libra, Aquário).",
  "água": "Água: emoção, intuição e empatia (Câncer, Escorpião, Peixes).",
};

export const MODALITIES = {
  cardinal: "Cardinal: começa as coisas e toma a iniciativa.",
  fixo: "Fixo: sustenta, persiste e resiste a mudanças.",
  "mutável": "Mutável: se adapta, flexibiliza e faz a transição.",
};

const MODALITY_ADJ = { cardinal: "cardinal", fixo: "fixo", "mutável": "mutável" };
const FAST = new Set(["moon", "asc", "mc"]);

/** Frase-síntese: planeta (o quê) + signo (como) + casa (onde). */
export function synthesis(p) {
  const P = POINTS[p.key], S = SIGNS[p.sign], H = HOUSES[p.house];
  if (!P || !S) return "";
  const where = H && !["asc", "mc"].includes(p.key) ? `, ${H.where}` : "";
  const t = P.theme[0].toUpperCase() + P.theme.slice(1);
  return `${t} se expressa${P.pl ? "m" : ""} ${S.how}${where}.`;
}

/** Explicação do grau dentro do signo (0° a 29°). */
export function degreeNote(p) {
  const d = Math.floor(p.degree);
  const third = d < 10 ? "primeiro" : d < 20 ? "segundo" : "último";
  let note = `Cada signo tem 30 graus. ${d}° fica no ${third} terço de ${p.sign}`;
  if (d === 0) note = `${p.name} acabou de entrar em ${p.sign} (0°)`;
  if (d === 29) note = `${p.name} está no último grau de ${p.sign}, quase mudando de signo`;
  if (FAST.has(p.key) && (p.degree < 1 || p.degree > 29)) {
    note += ". Como está na borda do signo, poucos minutos de diferença na hora de nascimento podem mudar o signo";
  }
  return note + ".";
}

export function signFacts(p) {
  return `Signo de ${p.element}, ${MODALITY_ADJ[p.modality]}, regido por ${p.ruler}.`;
}

export const RETRO_TEXT =
  "Retrógrado (℞): visto da Terra, o planeta parecia andar para trás no céu. Na astrologia, indica uma energia mais voltada para dentro, que se revisa antes de agir.";

/** Força do aspecto pela orbe (distância do ângulo exato). */
export function orbNote(orb) {
  if (orb < 1) return "Orbe abaixo de 1°: aspecto quase exato, muito marcante no mapa.";
  if (orb < 3) return "Orbe pequena: aspecto forte.";
  return "Orbe maior: aspecto presente, mas mais suave.";
}
