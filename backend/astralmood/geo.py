"""Cidades (latitude, longitude, fuso) e conversão da hora local de nascimento para UTC."""
from __future__ import annotations

import unicodedata
from datetime import date, datetime, time, timezone
from functools import lru_cache
from zoneinfo import ZoneInfo

import requests

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"

# Usadas quando a busca online falha (e nos testes).
FALLBACK_CITIES = [
    ("Ouro Preto", "Minas Gerais", "Brasil", -20.3856, -43.5035, "America/Sao_Paulo"),
    ("Belo Horizonte", "Minas Gerais", "Brasil", -19.9167, -43.9345, "America/Sao_Paulo"),
    ("São Paulo", "São Paulo", "Brasil", -23.5475, -46.6361, "America/Sao_Paulo"),
    ("Rio de Janeiro", "Rio de Janeiro", "Brasil", -22.9064, -43.1822, "America/Sao_Paulo"),
    ("Brasília", "Distrito Federal", "Brasil", -15.7797, -47.9297, "America/Sao_Paulo"),
    ("Salvador", "Bahia", "Brasil", -12.9711, -38.5108, "America/Bahia"),
    ("Recife", "Pernambuco", "Brasil", -8.0539, -34.8811, "America/Recife"),
    ("Fortaleza", "Ceará", "Brasil", -3.7172, -38.5431, "America/Fortaleza"),
    ("Manaus", "Amazonas", "Brasil", -3.1019, -60.025, "America/Manaus"),
    ("Belém", "Pará", "Brasil", -1.4558, -48.5044, "America/Belem"),
    ("Curitiba", "Paraná", "Brasil", -25.4278, -49.2731, "America/Sao_Paulo"),
    ("Porto Alegre", "Rio Grande do Sul", "Brasil", -30.0328, -51.2302, "America/Sao_Paulo"),
    ("Florianópolis", "Santa Catarina", "Brasil", -27.5967, -48.5492, "America/Sao_Paulo"),
    ("Goiânia", "Goiás", "Brasil", -16.6786, -49.2539, "America/Sao_Paulo"),
    ("Vitória", "Espírito Santo", "Brasil", -20.3194, -40.3378, "America/Sao_Paulo"),
    ("Lisboa", "Lisboa", "Portugal", 38.7167, -9.1333, "Europe/Lisbon"),
    ("Bogotá", "Bogotá D.C.", "Colômbia", 4.6097, -74.0817, "America/Bogota"),
]


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower())
    return "".join(c for c in s if not unicodedata.combining(c)).strip()


def _as_city(name, admin1, country, lat, lon, tz) -> dict:
    label = ", ".join(x for x in (name, admin1, country) if x)
    return {"name": name, "admin1": admin1, "country": country, "lat": lat, "lon": lon,
            "timezone": tz, "label": label}


def fallback_search(query: str, limit: int = 5) -> list[dict]:
    q = _norm(query.split(",")[0])
    hits = [c for c in FALLBACK_CITIES if _norm(c[0]).startswith(q)] or \
           [c for c in FALLBACK_CITIES if q in _norm(c[0])]
    return [_as_city(*c) for c in hits[:limit]]


@lru_cache(maxsize=512)
def search_cities(query: str, limit: int = 6) -> tuple[dict, ...]:
    """Busca cidades na API de geocodificação do Open-Meteo (dados GeoNames)."""
    query = query.strip()
    if len(query) < 2:
        return ()
    try:
        r = requests.get(GEOCODING_URL, params={"name": query, "count": limit, "language": "pt",
                                                "format": "json"}, timeout=6)
        r.raise_for_status()
        results = r.json().get("results") or []
        cities = [_as_city(x.get("name"), x.get("admin1"), x.get("country"), x["latitude"],
                           x["longitude"], x.get("timezone") or "UTC") for x in results]
        if cities:
            return tuple(cities)
    except (requests.RequestException, ValueError, KeyError):
        pass
    return tuple(fallback_search(query, limit))


def local_to_utc(d: date, t: time | None, tz_name: str) -> tuple[datetime, bool]:
    """Converte data e hora locais para UTC, considerando horário de verão histórico.

    Sem hora conhecida, usa 12h locais (o meio do dia minimiza o erro da Lua).
    Retorna (datetime UTC, hora_conhecida).
    """
    known = t is not None
    local = datetime.combine(d, t or time(12, 0)).replace(tzinfo=ZoneInfo(tz_name))
    return local.astimezone(timezone.utc), known
