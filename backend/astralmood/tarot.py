"""Baralho de tarô (78 cartas), tiragens e montagem do contexto para a leitura."""
from __future__ import annotations

import secrets

# Arcanos maiores: (nome, correspondência astrológica moderna, glifo, direita, invertida)
MAJORS = [
    ("O Louco", "Urano", "♅", "começos, espontaneidade, salto de fé, liberdade", "imprudência, hesitação, medo de arriscar"),
    ("O Mago", "Mercúrio", "☿", "vontade, habilidade, foco, transformar ideias em ação", "manipulação, talento desperdiçado, dispersão"),
    ("A Sacerdotisa", "Lua", "☽", "intuição, mistério, sabedoria interior, silêncio", "segredos, desconexão da intuição, ruído interno"),
    ("A Imperatriz", "Vênus", "♀", "abundância, criatividade, cuidado, fertilidade de ideias", "bloqueio criativo, descuido consigo, dependência"),
    ("O Imperador", "Áries", "♈", "estrutura, autoridade, estabilidade, limites claros", "rigidez, controle excessivo, autoritarismo"),
    ("O Hierofante", "Touro", "♉", "tradição, ensino, valores, pertencimento", "rebeldia, questionar regras, caminho próprio"),
    ("Os Enamorados", "Gêmeos", "♊", "escolhas, união, valores alinhados, afinidade", "desarmonia, escolha difícil, valores em conflito"),
    ("O Carro", "Câncer", "♋", "determinação, vitória, direção, autocontrole", "falta de rumo, dispersão, forçar demais"),
    ("A Força", "Leão", "♌", "coragem, paciência, compaixão, força interior", "insegurança, impulsividade, cansaço"),
    ("O Eremita", "Virgem", "♍", "introspecção, busca interior, sabedoria, recolhimento", "isolamento, solidão, fuga do mundo"),
    ("A Roda da Fortuna", "Júpiter", "♃", "ciclos, mudança, sorte, virada de fase", "resistência à mudança, fase difícil, repetição"),
    ("A Justiça", "Libra", "♎", "equilíbrio, verdade, responsabilidade, consequências", "parcialidade, fugir da responsabilidade, desequilíbrio"),
    ("O Enforcado", "Netuno", "♆", "pausa, nova perspectiva, entrega, espera fértil", "estagnação, sacrifício inútil, indecisão"),
    ("A Morte", "Escorpião", "♏", "fim de ciclo, transformação, renovação, deixar ir", "resistência a terminar, apego ao que acabou"),
    ("A Temperança", "Sagitário", "♐", "equilíbrio, moderação, paciência, integração", "excessos, desequilíbrio, pressa"),
    ("O Diabo", "Capricórnio", "♑", "apego, tentação, padrões que prendem, desejo", "libertação, quebrar correntes, consciência do padrão"),
    ("A Torre", "Marte", "♂", "ruptura, revelação, mudança súbita, verdade que liberta", "evitar o inevitável, medo de mudar, crise adiada"),
    ("A Estrela", "Aquário", "♒", "esperança, cura, inspiração, fé no futuro", "desânimo, falta de fé, desconexão"),
    ("A Lua", "Peixes", "♓", "ilusão, intuição, inconsciente, incerteza", "clareza chegando, medo superado, confusão se desfazendo"),
    ("O Sol", "Sol", "☉", "alegria, sucesso, vitalidade, clareza", "otimismo excessivo, alegria adiada, cansaço"),
    ("O Julgamento", "Plutão", "♇", "despertar, chamado, renascimento, avaliação honesta", "autocrítica excessiva, dúvida, ignorar o chamado"),
    ("O Mundo", "Saturno", "♄", "conclusão, realização, integração, ciclo completo", "pendências, ciclo incompleto, falta de fechamento"),
]

SUITS = {
    "copas": {"name": "Copas", "element": "água", "theme": "emoções, relacionamentos e intuição"},
    "paus": {"name": "Paus", "element": "fogo", "theme": "ação, criatividade e vontade"},
    "espadas": {"name": "Espadas", "element": "ar", "theme": "pensamentos, comunicação e conflitos"},
    "ouros": {"name": "Ouros", "element": "terra", "theme": "trabalho, corpo, dinheiro e segurança"},
}
RANKS = ["Ás", "Dois", "Três", "Quatro", "Cinco", "Seis", "Sete", "Oito", "Nove", "Dez",
         "Valete", "Cavaleiro", "Rainha", "Rei"]

# (direita, invertida) para cada carta de cada naipe, na ordem de RANKS
MINORS = {
    "copas": [
        ("novo amor, abertura emocional, compaixão", "emoções bloqueadas, vazio interior"),
        ("união, parceria, atração mútua", "desequilíbrio na relação, afastamento"),
        ("amizade, celebração, comunidade", "excessos, fofoca, sentir-se de fora"),
        ("apatia, contemplação, oportunidade ignorada", "despertar, aceitar o que é oferecido"),
        ("perda, luto, arrependimento", "aceitação, seguir em frente"),
        ("nostalgia, memórias, gentileza", "preso ao passado, idealizar o que foi"),
        ("fantasias, muitas opções, ilusão", "clareza, escolha feita"),
        ("partir, deixar para trás, busca de sentido", "medo de mudar, ficar por inércia"),
        ("satisfação, desejo realizado, gratidão", "insatisfação, prazer vazio"),
        ("harmonia familiar, felicidade duradoura", "conflitos em casa, expectativas frustradas"),
        ("mensagem afetiva, sensibilidade, curiosidade emocional", "imaturidade emocional, carência"),
        ("romance, proposta, seguir o coração", "promessas vazias, oscilação de humor"),
        ("empatia, cuidado, intuição", "dependência emocional, se anular pelo outro"),
        ("equilíbrio emocional, diplomacia, maturidade afetiva", "manipulação, volatilidade"),
    ],
    "paus": [
        ("inspiração, novo projeto, potencial", "atraso, falta de energia"),
        ("planejamento, decisão, olhar o futuro", "medo do desconhecido, adiar decisões"),
        ("expansão, progresso, perspectivas", "obstáculos, atrasos, frustração"),
        ("celebração, lar, estabilidade", "transição, falta de apoio"),
        ("competição, conflito, diferenças de ideias", "evitar conflito, trégua"),
        ("vitória, reconhecimento, confiança", "vaidade, medo de cair"),
        ("defender sua posição, perseverança", "ceder, sentir-se sobrecarregada"),
        ("rapidez, movimento, notícias", "atrasos, energia dispersa"),
        ("resiliência, último esforço, limites", "exaustão, desconfiança"),
        ("sobrecarga, responsabilidade, carga pesada", "delegar, soltar o peso"),
        ("entusiasmo, exploração, novas ideias", "falta de direção, empolgação passageira"),
        ("aventura, paixão, impulso", "pressa, imprudência"),
        ("confiança, carisma, determinação", "ciúme, insegurança"),
        ("liderança, visão, empreendedorismo", "autoritarismo, expectativas altas demais"),
    ],
    "espadas": [
        ("clareza, verdade, ideia nova", "confusão, mal-entendido"),
        ("indecisão, impasse, evitar ver", "excesso de informação, decisão que não espera"),
        ("mágoa, tristeza, verdade dolorosa", "recuperação, perdão"),
        ("descanso, pausa, recuperação", "esgotamento, inquietação"),
        ("conflito, vencer a qualquer custo", "reconciliação, arrependimento"),
        ("transição, deixar para trás, calmaria", "bagagem emocional, resistência"),
        ("estratégia, astúcia, segredo", "confissão, consciência pesada"),
        ("sentir-se presa, crenças limitantes", "libertação, nova perspectiva"),
        ("ansiedade, preocupação, noites mal dormidas", "esperança, pedir ajuda"),
        ("fim doloroso, fundo do poço, encerramento", "recomeço, recuperação lenta"),
        ("curiosidade, vigilância, ideias", "fofoca, falar sem pensar"),
        ("ambição, ação rápida, franqueza", "agressividade, precipitação"),
        ("independência, clareza, franqueza", "frieza, amargura"),
        ("autoridade intelectual, verdade, ética", "manipulação, rigidez"),
    ],
    "ouros": [
        ("oportunidade concreta, prosperidade, novo começo", "oportunidade perdida, má gestão"),
        ("equilíbrio, prioridades, adaptação", "desorganização, sobrecarga"),
        ("trabalho em equipe, aprendizado, competência", "falta de cooperação"),
        ("segurança, controle, economia", "apego, medo de perder"),
        ("dificuldade, sensação de exclusão", "recuperação, ajuda chegando"),
        ("generosidade, troca, partilha", "desequilíbrio entre dar e receber"),
        ("paciência, investimento a longo prazo", "impaciência, esforço sem retorno"),
        ("dedicação, aperfeiçoamento, ofício", "perfeccionismo, falta de foco"),
        ("independência, conforto, autossuficiência", "dependência, excesso de trabalho"),
        ("legado, família, estabilidade", "instabilidade, conflitos sobre herança e valores"),
        ("estudo, nova habilidade, oportunidade", "procrastinação"),
        ("constância, rotina, responsabilidade", "estagnação, tédio"),
        ("praticidade, cuidado, abundância", "desequilíbrio entre trabalho e vida"),
        ("estabilidade, sucesso, segurança", "ganância, rigidez"),
    ],
}

SPREADS = {
    "uma": {"name": "Uma carta", "description": "Uma mensagem para o momento ou um conselho rápido.",
            "positions": ["Mensagem"]},
    "tres": {"name": "Três cartas", "description": "O que trouxe você até aqui, como está agora e para onde a energia aponta.",
             "positions": ["Passado", "Presente", "Caminho"]},
    "cruz": {"name": "Cruz", "description": "Uma visão mais completa: situação, desafio, raiz, conselho e tendência.",
             "positions": ["Situação", "Desafio", "Raiz", "Conselho", "Tendência"]},
}


def _build_deck() -> list[dict]:
    deck = []
    for n, (name, astro, glyph, up, rev) in enumerate(MAJORS):
        deck.append({"id": f"maior-{n}", "name": name, "arcana": "maior", "number": n, "suit": None,
                     "astro": astro, "glyph": glyph, "upright": up, "reversed_meaning": rev})
    for suit, cards in MINORS.items():
        for i, (up, rev) in enumerate(cards):
            deck.append({"id": f"{suit}-{i + 1}", "name": f"{RANKS[i]} de {SUITS[suit]['name']}",
                         "arcana": "menor", "number": i + 1, "suit": suit, "rank": RANKS[i],
                         "element": SUITS[suit]["element"], "upright": up, "reversed_meaning": rev})
    return deck


DECK = _build_deck()
BY_ID = {c["id"]: c for c in DECK}
_rng = secrets.SystemRandom()


class TarotError(ValueError):
    pass


def card_view(card_id: str, reversed_: bool, position: str | None = None) -> dict:
    c = BY_ID.get(card_id)
    if c is None:
        raise TarotError(f"Carta desconhecida: {card_id!r}")
    return {**c, "reversed": bool(reversed_), "position": position,
            "keywords": c["reversed_meaning"] if reversed_ else c["upright"]}


def draw(spread: str = "tres", reversals: bool = True) -> dict:
    """Embaralha o baralho inteiro e tira as cartas da tiragem escolhida."""
    if spread not in SPREADS:
        raise TarotError(f"Tiragem desconhecida: {spread!r}")
    sp = SPREADS[spread]
    picks = _rng.sample(DECK, len(sp["positions"]))
    cards = [card_view(c["id"], reversals and _rng.random() < 0.3, pos)
             for c, pos in zip(picks, sp["positions"])]
    return {"spread": {"id": spread, **sp}, "cards": cards}


def rebuild(spread: str, cards: list[dict]) -> dict:
    """Reconstrói uma tiragem a partir de ids (o servidor não confia em textos vindos do navegador)."""
    if spread not in SPREADS:
        raise TarotError(f"Tiragem desconhecida: {spread!r}")
    sp = SPREADS[spread]
    if len(cards) != len(sp["positions"]):
        raise TarotError("O número de cartas não corresponde à tiragem.")
    ids = [c.get("id") for c in cards]
    if len(set(ids)) != len(ids):
        raise TarotError("Cartas repetidas na tiragem.")
    views = [card_view(c.get("id"), c.get("reversed", False), pos) for c, pos in zip(cards, sp["positions"])]
    return {"spread": {"id": spread, **sp}, "cards": views}


def describe(reading: dict, question: str | None) -> str:
    """Texto da tiragem usado como contexto para o modelo de linguagem."""
    sp = reading["spread"]
    q = (question or "").strip()
    lines = [f"Tiragem: {sp['name']} ({sp['description']})",
             f"Pergunta: {q}" if q else "Sem pergunta: a pessoa pediu uma leitura geral do momento."]
    for c in reading["cards"]:
        orient = "invertida" if c["reversed"] else "na posição normal"
        extra = (f", correspondência astrológica: {c['astro']}" if c["arcana"] == "maior"
                 else f", naipe de {SUITS[c['suit']]['name']} ({SUITS[c['suit']]['element']}: {SUITS[c['suit']]['theme']})")
        lines.append(f"- {c['position']}: {c['name']} {orient} (arcano {c['arcana']}{extra}). "
                     f"Palavras-chave: {c['keywords']}.")
    return "\n".join(lines)
