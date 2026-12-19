"""Regras de negócio: mapas, sinastria, céu de hoje e o chat com ferramentas."""
from __future__ import annotations

import os
import re
from datetime import date, datetime, time
from typing import Any

from . import chart as ch
from . import geo
from . import tarot
from .prompts import tarot_prompt
from .rag import format_docs, get_retriever


class InputError(ValueError):
    """Dados de entrada inválidos (vira HTTP 400 na API)."""


# ------------------------------------------------------------------ dados de nascimento
def parse_date(s: str) -> date:
    s = (s or "").strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            d = datetime.strptime(s, fmt).date()
            if not 1800 <= d.year <= 2100:
                raise InputError("Use uma data entre 1800 e 2100.")
            return d
        except ValueError:
            continue
    raise InputError(f"Data inválida: {s!r}. Use AAAA-MM-DD ou DD/MM/AAAA.")


def parse_time(s: str | None) -> time | None:
    s = (s or "").strip().lower().replace("h", ":")
    if not s:
        return None
    m = re.fullmatch(r"(\d{1,2})(?::(\d{1,2}))?:?", s)
    if not m:
        raise InputError(f"Hora inválida: {s!r}. Use HH:MM.")
    h, mi = int(m.group(1)), int(m.group(2) or 0)
    if not (0 <= h < 24 and 0 <= mi < 60):
        raise InputError(f"Hora inválida: {s!r}.")
    return time(h, mi)


def resolve_place(birth: dict) -> dict:
    """Usa lat/lon/fuso enviados pelo frontend ou busca a cidade pelo nome."""
    if birth.get("lat") is not None and birth.get("lon") is not None and birth.get("timezone"):
        return {"lat": float(birth["lat"]), "lon": float(birth["lon"]), "timezone": birth["timezone"],
                "label": birth.get("city") or birth.get("place") or ""}
    city = (birth.get("city") or "").strip()
    if not city:
        raise InputError("Informe a cidade de nascimento.")
    found = geo.search_cities(city, 1)
    if not found:
        raise InputError(f"Não encontrei a cidade {city!r}. Tente incluir o estado ou o país.")
    c = found[0]
    return {"lat": c["lat"], "lon": c["lon"], "timezone": c["timezone"], "label": c["label"]}


def compute_chart(birth: dict) -> dict:
    d = parse_date(birth.get("date", ""))
    t = parse_time(birth.get("time"))
    place = resolve_place(birth)
    dt_utc, known = geo.local_to_utc(d, t, place["timezone"])
    c = ch.natal_chart(dt_utc, place["lat"], place["lon"], name=(birth.get("name") or "").strip(),
                       place=place["label"], time_known=known)
    c["input"] = {"date": d.isoformat(), "time": t.strftime("%H:%M") if t else None,
                  "timezone": place["timezone"], "lat": place["lat"], "lon": place["lon"]}
    return c


def compute_synastry(a: dict, b: dict) -> dict:
    ca, cb = compute_chart(a), compute_chart(b)
    return {"chart_a": ca, "chart_b": cb, "synastry": ch.synastry(ca, cb)}


def compute_sky(profile: dict | None = None) -> dict:
    natal = compute_chart(profile) if profile and profile.get("date") else None
    return ch.sky_now(natal=natal)


# ------------------------------------------------------------------ tarô
def tarot_draw(spread: str = "tres", reversals: bool = True) -> dict:
    try:
        return tarot.draw(spread, reversals)
    except tarot.TarotError as e:
        raise InputError(str(e)) from e


def tarot_read(spread: str, cards: list[dict], question: str | None = None, profile: dict | None = None,
               provider=None) -> dict:
    from .llm import get_provider

    if question and len(question) > 500:
        raise InputError("Pergunta muito longa (máximo de 500 caracteres).")
    try:
        reading = tarot.rebuild(spread, cards)
    except tarot.TarotError as e:
        raise InputError(str(e)) from e
    summary = None
    if profile and profile.get("date"):
        try:
            summary = compute_chart(profile)["summary"]
        except InputError:
            summary = None
    provider = provider or get_provider()
    text = provider.generate(tarot_prompt(tarot.describe(reading, question), summary))
    return {"reading": text, "mode": provider.name, **reading}


# ------------------------------------------------------------------ ferramentas do modelo
TOOL_DECLARATIONS = [
    {
        "name": "meu_mapa",
        "description": "Retorna o mapa natal já calculado da pessoa que está conversando (se ela informou os dados).",
    },
    {
        "name": "calcular_mapa",
        "description": "Calcula o mapa natal de qualquer pessoa a partir de data, hora (opcional) e cidade de nascimento.",
        "parameters": {
            "type": "object",
            "properties": {
                "nome": {"type": "string", "description": "Nome ou apelido da pessoa"},
                "data": {"type": "string", "description": "Data de nascimento, AAAA-MM-DD"},
                "hora": {"type": "string", "description": "Hora local de nascimento, HH:MM (vazio se desconhecida)"},
                "cidade": {"type": "string", "description": "Cidade de nascimento, com estado ou país se possível"},
            },
            "required": ["data", "cidade"],
        },
    },
    {
        "name": "sinastria",
        "description": ("Compara dois mapas (compatibilidade amorosa, amizade, trabalho). Se a primeira pessoa "
                        "for quem está conversando, use usar_meu_mapa=true e passe só os dados da outra pessoa."),
        "parameters": {
            "type": "object",
            "properties": {
                "usar_meu_mapa": {"type": "boolean"},
                "nome_a": {"type": "string"}, "data_a": {"type": "string"}, "hora_a": {"type": "string"},
                "cidade_a": {"type": "string"},
                "nome_b": {"type": "string"}, "data_b": {"type": "string"}, "hora_b": {"type": "string"},
                "cidade_b": {"type": "string"},
            },
            "required": ["data_b", "cidade_b"],
        },
    },
    {
        "name": "ceu_de_hoje",
        "description": ("Posições atuais dos planetas, fase da Lua, retrógrados e, se a pessoa tiver mapa, "
                        "os trânsitos sobre ele."),
    },
    {
        "name": "tirar_cartas",
        "description": ("Tira cartas de tarô de verdade (embaralhamento aleatório) para a pessoa. Use quando ela "
                        "pedir uma tiragem, uma carta do dia ou um conselho do tarô. Depois interprete as cartas."),
        "parameters": {
            "type": "object",
            "properties": {
                "tiragem": {"type": "string", "enum": ["uma", "tres", "cruz"],
                            "description": "uma = 1 carta; tres = passado, presente e caminho; cruz = 5 cartas"},
            },
            "required": ["tiragem"],
        },
    },
    {
        "name": "buscar_conhecimento",
        "description": "Busca trechos na base de conhecimento de astrologia do AstralMood.",
        "parameters": {"type": "object", "properties": {"consulta": {"type": "string"}}, "required": ["consulta"]},
    },
]

TOOL_LABELS = {
    "meu_mapa": "🪐 Consultou o seu mapa",
    "calcular_mapa": "🔭 Calculou um mapa natal",
    "sinastria": "💞 Comparou dois mapas",
    "ceu_de_hoje": "🌙 Olhou o céu de agora",
    "buscar_conhecimento": "📚 Consultou a base de conhecimento",
    "tirar_cartas": "🃏 Tirou cartas do tarô",
}


class ToolRunner:
    """Executa as ferramentas chamadas pelo modelo e guarda o que foi usado."""

    def __init__(self, profile: dict | None):
        self.profile = profile if profile and profile.get("date") else None
        self._profile_chart = None
        self.trace: list[dict] = []
        self.sources: list[str] = []
        self.cards: dict | None = None

    def profile_chart(self) -> dict | None:
        if self.profile and self._profile_chart is None:
            self._profile_chart = compute_chart(self.profile)
        return self._profile_chart

    def run(self, name: str, args: dict[str, Any]) -> dict:
        self.trace.append({"name": name, "label": TOOL_LABELS.get(name, name), "args": args})
        try:
            return {"ok": True, "resultado": self._run(name, args or {})}
        except InputError as e:
            return {"ok": False, "erro": str(e)}

    def _run(self, name: str, a: dict) -> str:
        if name == "meu_mapa":
            c = self.profile_chart()
            return c["summary"] if c else "A pessoa ainda não informou data, hora e cidade de nascimento."
        if name == "calcular_mapa":
            c = compute_chart({"name": a.get("nome"), "date": a.get("data"), "time": a.get("hora"),
                               "city": a.get("cidade")})
            return c["summary"]
        if name == "sinastria":
            if a.get("usar_meu_mapa"):
                if not self.profile:
                    raise InputError("A pessoa ainda não informou os próprios dados de nascimento.")
                pa = self.profile
            else:
                pa = {"name": a.get("nome_a"), "date": a.get("data_a"), "time": a.get("hora_a"),
                      "city": a.get("cidade_a")}
            pb = {"name": a.get("nome_b"), "date": a.get("data_b"), "time": a.get("hora_b"), "city": a.get("cidade_b")}
            return compute_synastry(pa, pb)["synastry"]["summary"]
        if name == "ceu_de_hoje":
            return compute_sky(self.profile)["summary"]
        if name == "tirar_cartas":
            r = tarot_draw(a.get("tiragem") or "tres")
            self.cards = r
            return tarot.describe(r, None) + "\nInterprete essas cartas na resposta, ligando-as ao que a pessoa perguntou."
        if name == "buscar_conhecimento":
            hits = get_retriever().search(a.get("consulta", ""), 4)
            self.sources += [d.title for d, _ in hits if d.title not in self.sources]
            return format_docs([d for d, _ in hits]) or "Nada encontrado."
        raise InputError(f"Ferramenta desconhecida: {name}")


# ------------------------------------------------------------------ chat
def chat(message: str, history: list[dict] | None = None, profile: dict | None = None,
         provider=None) -> dict:
    from .llm import get_provider  # import tardio: o SDK do Gemini só é necessário com chave

    message = (message or "").strip()
    if not message:
        raise InputError("Mensagem vazia.")
    if len(message) > 2000:
        raise InputError("Mensagem muito longa (máximo de 2000 caracteres).")
    runner = ToolRunner(profile)
    hits = get_retriever().search(message, 4)
    docs = [d for d, _ in hits]
    runner.sources += [d.title for d in docs]
    profile_summary = None
    try:
        pc = runner.profile_chart()
        profile_summary = pc["summary"] if pc else None
    except InputError:
        profile_summary = None
    provider = provider or get_provider()
    reply = provider.reply(message, history or [], profile_summary, format_docs(docs), runner)
    return {"reply": reply, "tools": runner.trace, "sources": runner.sources[:6], "mode": provider.name,
            "cards": runner.cards["cards"] if runner.cards else None}


def model_name() -> str:
    return os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
