"""API HTTP do AstralMood (FastAPI). Também serve o frontend compilado, se existir."""
from __future__ import annotations

import logging
import os
import time
from collections import defaultdict, deque
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import geo, service
from .llm import get_provider

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
log = logging.getLogger("astralmood.api")

app = FastAPI(title="AstralMood API", version="1.0.0")


class Birth(BaseModel):
    name: str | None = Field(default=None, max_length=60)
    date: str = Field(max_length=10)
    time: str | None = Field(default=None, max_length=5)
    city: str | None = Field(default=None, max_length=120)
    lat: float | None = Field(default=None, ge=-90, le=90)
    lon: float | None = Field(default=None, ge=-180, le=180)
    timezone: str | None = Field(default=None, max_length=64)


class Turn(BaseModel):
    role: str = Field(max_length=10)
    text: str = Field(max_length=6000)


class ChatIn(BaseModel):
    message: str = Field(max_length=2000)
    history: list[Turn] = Field(default_factory=list, max_length=40)
    profile: Birth | None = None


class SynastryIn(BaseModel):
    a: Birth
    b: Birth


class TarotDrawIn(BaseModel):
    spread: str = Field(default="tres", max_length=10)
    reversals: bool = True


class TarotCardIn(BaseModel):
    id: str = Field(max_length=20)
    reversed: bool = False


class TarotReadIn(BaseModel):
    spread: str = Field(max_length=10)
    cards: list[TarotCardIn] = Field(max_length=10)
    question: str | None = Field(default=None, max_length=500)
    profile: Birth | None = None


class SkyIn(BaseModel):
    profile: Birth | None = None


# ------------------------------------------------------------ limite de uso do chat
RATE_PER_MINUTE = int(os.getenv("RATE_PER_MINUTE", "12"))
RATE_PER_DAY = int(os.getenv("RATE_PER_DAY", "150"))
_hits: dict[str, deque] = defaultdict(deque)


def check_rate(request: Request) -> None:
    ip = (request.headers.get("x-forwarded-for") or (request.client.host if request.client else "?")).split(",")[0]
    now = time.time()
    q = _hits[ip]
    while q and now - q[0] > 86400:
        q.popleft()
    if len(q) >= RATE_PER_DAY or sum(1 for t in q if now - t < 60) >= RATE_PER_MINUTE:
        raise HTTPException(429, "Muitas perguntas seguidas. Respire fundo e tente de novo em um minutinho. 🌙")
    q.append(now)


def _run(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except service.InputError as e:
        raise HTTPException(400, str(e)) from e


# ------------------------------------------------------------ rotas
@app.get("/api/health")
def health():
    p = get_provider()
    return {"status": "ok", "mode": p.name, "model": getattr(p, "model", None)}


@app.get("/api/cities")
def cities(q: str = ""):
    return {"results": list(geo.search_cities(q[:80]))}


@app.post("/api/chart")
def chart(birth: Birth):
    return _run(service.compute_chart, birth.model_dump())


@app.post("/api/synastry")
def synastry(body: SynastryIn):
    return _run(service.compute_synastry, body.a.model_dump(), body.b.model_dump())


@app.post("/api/sky")
def sky(body: SkyIn):
    return _run(service.compute_sky, body.profile.model_dump() if body.profile else None)


@app.post("/api/tarot/draw")
def tarot_draw(body: TarotDrawIn):
    return _run(service.tarot_draw, body.spread, body.reversals)


@app.post("/api/tarot/read")
def tarot_read(body: TarotReadIn, request: Request):
    check_rate(request)
    try:
        return _run(service.tarot_read, body.spread, [c.model_dump() for c in body.cards], body.question,
                    body.profile.model_dump() if body.profile else None)
    except HTTPException:
        raise
    except Exception as e:
        log.exception("Falha na leitura de tarô")
        raise _provider_error(e) from e


@app.post("/api/chat")
def chat(body: ChatIn, request: Request):
    check_rate(request)
    try:
        return _run(service.chat, body.message, [t.model_dump() for t in body.history],
                    body.profile.model_dump() if body.profile else None)
    except HTTPException:
        raise
    except Exception as e:  # erro do provedor (cota, rede, chave inválida...)
        log.exception("Falha no chat")
        raise _provider_error(e) from e


def _provider_error(e: Exception) -> HTTPException:
    msg = str(e)
    if "429" in msg or "RESOURCE_EXHAUSTED" in msg:
        return HTTPException(503, "A cota gratuita do Gemini acabou por agora. Tente mais tarde. ✨")
    if "NOT_FOUND" in msg and "model" in msg.lower():
        return HTTPException(502, "Esse modelo do Gemini não está disponível para a sua chave. "
                                  "Troque o GEMINI_MODEL no .env (veja o log do servidor).")
    if "API_KEY_INVALID" in msg or "API key not valid" in msg:
        return HTTPException(502, "A chave do Gemini não é válida. Confira a GEMINI_API_KEY no arquivo .env.")
    return HTTPException(502, "Não consegui falar com o modelo agora. Tente de novo em instantes.")


# ------------------------------------------------------------ frontend compilado
DIST = Path(os.getenv("FRONTEND_DIST", Path(__file__).resolve().parents[2] / "frontend" / "dist"))
if DIST.is_dir():
    app.mount("/assets", StaticFiles(directory=DIST / "assets"), name="assets")

    @app.get("/{path:path}", include_in_schema=False)
    def spa(path: str):
        f = DIST / path
        if path and f.is_file() and DIST in f.resolve().parents:
            return FileResponse(f)
        return FileResponse(DIST / "index.html")
