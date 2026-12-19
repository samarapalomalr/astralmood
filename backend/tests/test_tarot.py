import pytest

from astralmood import service, tarot
from astralmood.llm import DemoProvider


def test_deck_has_78_unique_cards():
    assert len(tarot.DECK) == 78
    assert len({c["id"] for c in tarot.DECK}) == 78
    assert sum(1 for c in tarot.DECK if c["arcana"] == "maior") == 22
    assert all(c["upright"] and c["reversed_meaning"] for c in tarot.DECK)


@pytest.mark.parametrize("spread,n", [("uma", 1), ("tres", 3), ("cruz", 5)])
def test_draw_sizes_and_no_repeats(spread, n):
    r = tarot.draw(spread)
    ids = [c["id"] for c in r["cards"]]
    assert len(ids) == n == len(set(ids))
    assert [c["position"] for c in r["cards"]] == tarot.SPREADS[spread]["positions"]


def test_draw_without_reversals():
    for _ in range(20):
        assert not any(c["reversed"] for c in tarot.draw("cruz", reversals=False)["cards"])


def test_rebuild_validates_input():
    with pytest.raises(tarot.TarotError):
        tarot.rebuild("tres", [{"id": "maior-0"}])
    with pytest.raises(tarot.TarotError):
        tarot.rebuild("uma", [{"id": "nao-existe"}])
    with pytest.raises(tarot.TarotError):
        tarot.rebuild("tres", [{"id": "maior-0"}, {"id": "maior-0"}, {"id": "copas-1"}])
    r = tarot.rebuild("uma", [{"id": "maior-13", "reversed": True}])
    assert r["cards"][0]["keywords"] == tarot.BY_ID["maior-13"]["reversed_meaning"]


def test_describe_includes_question_and_positions():
    r = tarot.rebuild("tres", [{"id": "maior-19"}, {"id": "copas-2"}, {"id": "espadas-3", "reversed": True}])
    text = tarot.describe(r, "Como está minha vida amorosa?")
    assert "Pergunta: Como está minha vida amorosa?" in text
    assert "Passado: O Sol" in text and "invertida" in text and "Copas" in text


def test_tarot_read_demo_and_chat_tool():
    out = service.tarot_read("uma", [{"id": "maior-17"}], None, None, provider=DemoProvider())
    assert "A Estrela" in out["reading"] and out["mode"] == "demo"
    runner = service.ToolRunner(None)
    res = runner.run("tirar_cartas", {"tiragem": "uma"})
    assert res["ok"] and runner.cards and len(runner.cards["cards"]) == 1
