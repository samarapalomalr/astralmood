"""Recuperação na base de conhecimento (BM25 em português, sem dependências)."""
from __future__ import annotations

import math
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

KNOWLEDGE_DIR = Path(__file__).parent / "knowledge"

STOPWORDS = set("""
a o as os um uma uns umas de do da dos das no na nos nas em por para pra com sem sob sobre
e ou mas que se ao aos à às é ser são foi era como mais menos muito muita muitos muitas
eu tu ele ela nós vós eles elas me te lhe nos vos lhes meu minha meus minhas seu sua seus suas
esse essa isso este esta isto aquele aquela aquilo qual quais quando onde porque porquê quem
tem ter há já não sim também só ainda bem mal então assim pelo pela pelos pelas num numa
vai vou fala falar significa significado sobre quero saber diz dizer explica explique
""".split())


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKD", text.lower())
    return "".join(c for c in text if not unicodedata.combining(c))


def stem(token: str) -> str:
    """Radicalização bem leve: tira plurais e algumas terminações comuns."""
    for suf in ("coes", "oes", "aes", "ais", "eis", "es", "s"):
        if len(token) > 4 and token.endswith(suf):
            return token[: -len(suf)]
    return token


def tokenize(text: str) -> list[str]:
    t = normalize(text)
    t = re.sub(r"\bcasa\s+(\d{1,2})\b", r"casa\1", t)  # "casa 7" vira um token só
    words = re.findall(r"[a-z0-9]+", t)
    return [stem(w) for w in words if w not in STOPWORDS and (len(w) > 1 or w.isdigit())]


# Entidades reconhecidas diretamente na pergunta (título da seção correspondente)
ENTITY_PATTERNS = {
    "Sol": r"\bsol(ar)?\b", "Lua": r"\blua(r)?\b|\blunar\b", "Ascendente": r"\bascendente\b",
    "Meio do Céu": r"\bmeio do ceu\b", "Mercúrio": r"\bmercurio\b", "Vênus": r"\bvenus\b",
    "Marte": r"\bmarte\b", "Júpiter": r"\bjupiter\b", "Saturno": r"\bsaturno\b", "Urano": r"\burano\b",
    "Netuno": r"\bnetuno\b", "Plutão": r"\bplutao\b", "Nodos lunares": r"\bnodos?\b",
    "Retrogradação": r"\bretrogra", "Áries": r"\baries\b|\bariana", "Touro": r"\btouro\b|\btaurin",
    "Gêmeos": r"\bgemeos\b|\bgeminian", "Câncer": r"\bcancer\b|\bcancerian",
    "Leão": r"\bleao\b|\bleonin", "Virgem": r"\bvirgem\b|\bvirginian", "Libra": r"\blibra\b|\blibrian",
    "Escorpião": r"\bescorpiao\b|\bescorpian", "Sagitário": r"\bsagitario\b|\bsagitarian",
    "Capricórnio": r"\bcapricornio\b|\bcapricornian", "Aquário": r"\baquario\b|\baquarian",
    "Peixes": r"\bpeixes\b|\bpiscian", "Conjunção": r"\bconjun", "Sextil": r"\bsextil",
    "Quadratura": r"\bquadratura", "Trígono": r"\btrigono", "Oposição": r"\boposi",
    "O que é o tarô": r"\btaro\b|\btarot\b", "Cartas invertidas": r"\binvertid",
    "Arcanos maiores": r"\barcanos? maior", "Arcanos menores e naipes": r"\barcanos? menor|\bnaipe",
}
ORDINALS = {"primeira": 1, "segunda": 2, "terceira": 3, "quarta": 4, "quinta": 5, "sexta": 6,
            "setima": 7, "oitava": 8, "nona": 9, "decima primeira": 11, "decima segunda": 12, "decima": 10}


def entities(query: str) -> list[str]:
    q = normalize(query)
    found = [title for title, pat in ENTITY_PATTERNS.items() if re.search(pat, q)]
    for m in re.finditer(r"\bcasa\s+(\d{1,2})\b", q):
        if 1 <= int(m.group(1)) <= 12:
            found.append(f"Casa {int(m.group(1))}")
    for word, n in ORDINALS.items():
        if re.search(rf"\b{word} casa\b", q):
            found.append(f"Casa {n}")
            break
    return found


@dataclass
class Doc:
    id: str
    title: str
    source: str
    text: str
    tags: list[str] = field(default_factory=list)
    tokens: list[str] = field(default_factory=list)


def load_docs(folder: Path = KNOWLEDGE_DIR) -> list[Doc]:
    docs = []
    for path in sorted(folder.glob("*.md")):
        current = None
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("## "):
                if current:
                    docs.append(current)
                title = line[3:].strip()
                current = Doc(id=f"{path.stem}:{normalize(title).replace(' ', '-')}", title=title,
                              source=path.stem, text="")
            elif current is not None and line.startswith("tags:"):
                current.tags = [t.strip() for t in line[5:].split(",") if t.strip()]
            elif current is not None and line.strip():
                current.text += (" " if current.text else "") + line.strip()
        if current:
            docs.append(current)
    for d in docs:
        # título e tags contam em triplo
        d.tokens = tokenize(d.text) + 3 * (tokenize(d.title) + tokenize(" ".join(d.tags)))
    return docs


class Retriever:
    def __init__(self, docs: list[Doc] | None = None, k1: float = 1.4, b: float = 0.7):
        self.docs = docs if docs is not None else load_docs()
        self.k1, self.b = k1, b
        self.tf = [Counter(d.tokens) for d in self.docs]
        self.avgdl = sum(len(d.tokens) for d in self.docs) / max(1, len(self.docs))
        df = Counter(t for tf in self.tf for t in tf)
        n = len(self.docs)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}
        self.by_title = {normalize(d.title): d for d in self.docs}

    def search(self, query: str, k: int = 4) -> list[tuple[Doc, float]]:
        """Busca híbrida: seções das entidades citadas primeiro, depois BM25."""
        hits = []
        for title in entities(query):
            d = self.get(title)
            if d and all(d.id != h.id for h, _ in hits):
                hits.append((d, 100.0))
        for d, s in self.bm25(query, k + len(hits)):
            if all(d.id != h.id for h, _ in hits):
                hits.append((d, s))
        return hits[:max(k, min(len(hits), 6))] if len(hits) > k else hits

    def bm25(self, query: str, k: int = 4) -> list[tuple[Doc, float]]:
        q = tokenize(query)
        scores = []
        for d, tf in zip(self.docs, self.tf):
            s = 0.0
            dl = len(d.tokens)
            for t in q:
                if t not in tf:
                    continue
                f = tf[t]
                s += self.idf[t] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * dl / self.avgdl))
            if s > 0:
                scores.append((d, s))
        scores.sort(key=lambda x: -x[1])
        return scores[:k]

    def get(self, title: str) -> Doc | None:
        return self.by_title.get(normalize(title))

    def for_chart(self, chart: dict, keys=("sun", "moon", "asc")) -> list[Doc]:
        """Seções diretamente ligadas aos pontos principais de um mapa."""
        names = {"sun": "Sol", "moon": "Lua", "asc": "Ascendente"}
        out, seen = [], set()
        for p in chart["points"]:
            if p["key"] not in keys:
                continue
            for title in (names[p["key"]], p["sign"]):
                d = self.get(title)
                if d and d.id not in seen:
                    seen.add(d.id)
                    out.append(d)
        return out


def format_docs(docs: list[Doc]) -> str:
    return "\n\n".join(f"[{d.title}] (fonte: {d.source})\n{d.text}" for d in docs)


_retriever: Retriever | None = None


def get_retriever() -> Retriever:
    global _retriever
    if _retriever is None:
        _retriever = Retriever()
    return _retriever
