from datetime import date, time

import pytest

from astralmood import chart as ch
from astralmood import geo, service
from astralmood.llm import DemoProvider
from astralmood.rag import entities, get_retriever

BIRTH = {"name": "Teste", "date": "1995-07-28", "time": "08:15", "lat": -20.3856, "lon": -43.5035,
         "timezone": "America/Sao_Paulo", "city": "Ouro Preto"}


def test_brazil_historical_dst():
    # 1995-02-01: horário de verão em vigor no Sudeste (UTC-2)
    dt, _ = geo.local_to_utc(date(1995, 2, 1), time(10, 0), "America/Sao_Paulo")
    assert dt.hour == 12
    dt, _ = geo.local_to_utc(date(1995, 7, 1), time(10, 0), "America/Sao_Paulo")
    assert dt.hour == 13


def test_chart_structure():
    c = service.compute_chart(BIRTH)
    keys = {p["key"] for p in c["points"]}
    assert {"sun", "moon", "asc", "mc", "pluto", "node"} <= keys
    assert len(c["houses"]) == 12
    assert ch.point(c, "sun")["sign"] == "Leão"
    asc = ch.point(c, "asc")
    assert asc["house"] == 1
    assert "Ascendente" in c["summary"]


def test_chart_without_time_has_no_houses():
    c = service.compute_chart({**BIRTH, "time": ""})
    assert c["houses"] is None and not c["time_known"]
    assert all(p["key"] not in ("asc", "mc") for p in c["points"])


def test_input_validation():
    with pytest.raises(service.InputError):
        service.parse_date("31/02/2000")
    with pytest.raises(service.InputError):
        service.parse_time("25:00")
    assert service.parse_time("7h30") == time(7, 30)
    assert service.parse_date("28/07/1995") == date(1995, 7, 28)


def test_synastry_and_sky():
    other = {**BIRTH, "name": "Outra", "date": "1996-02-10", "time": "21:40"}
    s = service.compute_synastry(BIRTH, other)["synastry"]
    assert 0 <= s["harmony"] <= 100
    assert s["aspects"] and all(a["nature"] in ("harmônico", "tenso", "neutro") for a in s["aspects"])
    sky = service.compute_sky(BIRTH)
    assert sky["moon_phase"]["name"] and sky["transits"] is not None


def test_retrieval_entities():
    assert entities("O que é a sétima casa?") == ["Casa 7"]
    assert set(entities("sou ariana com lua em peixes")) >= {"Áries", "Lua", "Peixes"}
    titles = [d.title for d, _ in get_retriever().search("mercúrio retrógrado", 4)]
    assert titles[:2] == ["Mercúrio", "Retrogradação"]


def test_tools_and_demo_chat():
    runner = service.ToolRunner(BIRTH)
    out = runner.run("calcular_mapa", {"data": "2000-01-01", "hora": "12:00", "cidade": "Recife"})
    assert out["ok"] and "Sol" in out["resultado"]
    bad = runner.run("calcular_mapa", {"data": "ontem", "cidade": "Recife"})
    assert not bad["ok"]
    r = service.chat("Como está o céu hoje?", [], BIRTH, provider=DemoProvider())
    assert r["mode"] == "demo" and r["tools"][0]["name"] == "ceu_de_hoje"


def test_fallback_city_search():
    assert geo.fallback_search("ouro")[0]["timezone"] == "America/Sao_Paulo"
