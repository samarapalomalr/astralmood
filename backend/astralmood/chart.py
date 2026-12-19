"""Mapa natal, sinastria e céu do momento, a partir das efemérides."""
from __future__ import annotations

from datetime import datetime, timezone

from . import ephemeris as eph

SIGNS = [
    # nome, glifo, elemento, modalidade, regente
    ("Áries", "♈", "fogo", "cardinal", "Marte"),
    ("Touro", "♉", "terra", "fixo", "Vênus"),
    ("Gêmeos", "♊", "ar", "mutável", "Mercúrio"),
    ("Câncer", "♋", "água", "cardinal", "Lua"),
    ("Leão", "♌", "fogo", "fixo", "Sol"),
    ("Virgem", "♍", "terra", "mutável", "Mercúrio"),
    ("Libra", "♎", "ar", "cardinal", "Vênus"),
    ("Escorpião", "♏", "água", "fixo", "Plutão"),
    ("Sagitário", "♐", "fogo", "mutável", "Júpiter"),
    ("Capricórnio", "♑", "terra", "cardinal", "Saturno"),
    ("Aquário", "♒", "ar", "fixo", "Urano"),
    ("Peixes", "♓", "água", "mutável", "Netuno"),
]

BODY_INFO = {
    "sun": ("Sol", "☉"), "moon": ("Lua", "☽"), "mercury": ("Mercúrio", "☿"),
    "venus": ("Vênus", "♀"), "mars": ("Marte", "♂"), "jupiter": ("Júpiter", "♃"),
    "saturn": ("Saturno", "♄"), "uranus": ("Urano", "♅"), "neptune": ("Netuno", "♆"),
    "pluto": ("Plutão", "♇"), "node": ("Nodo Norte", "☊"),
    "asc": ("Ascendente", "AC"), "mc": ("Meio do Céu", "MC"),
}

# nome, ângulo, orbe, natureza
ASPECTS = [
    ("conjunção", 0, 8, "neutro", "☌"),
    ("oposição", 180, 8, "tenso", "☍"),
    ("trígono", 120, 7, "harmônico", "△"),
    ("quadratura", 90, 7, "tenso", "□"),
    ("sextil", 60, 5, "harmônico", "⚹"),
]

PERSONAL = {"sun", "moon", "mercury", "venus", "mars", "asc", "mc"}


def sign_of(lon: float) -> dict:
    i = int(eph.norm360(lon) // 30)
    name, glyph, element, modality, ruler = SIGNS[i]
    deg = eph.norm360(lon) - 30 * i
    d = int(deg)
    m = int(round((deg - d) * 60))
    if m == 60:
        d, m = d + 1, 0
    return {"sign": name, "sign_glyph": glyph, "element": element, "modality": modality, "ruler": ruler,
            "index": i, "degree": round(deg, 2), "label": f"{d}°{m:02d}' {name}"}


def _point(key: str, lon: float, cusps: list[float] | None, extra: dict | None = None) -> dict:
    name, glyph = BODY_INFO[key]
    p = {**sign_of(lon), "key": key, "name": name, "glyph": glyph, "lon": round(lon, 4)}
    if cusps:
        p["house"] = eph.house_of(lon, cusps)
    if extra:
        p.update(extra)
    return p


def aspects_between(a: list[dict], b: list[dict] | None = None, orb_factor: float = 1.0) -> list[dict]:
    """Aspectos maiores entre pontos (dentro de um mapa, ou entre dois mapas se `b` for dado)."""
    same = b is None
    b = a if same else b
    out = []
    for i, p in enumerate(a):
        for j, q in enumerate(b):
            if same and j <= i:
                continue
            if same and {p["key"], q["key"]} <= {"asc", "mc"}:
                continue
            if {p["key"], q["key"]} == {"node"}:
                continue
            sep = abs(eph.norm360(p["lon"] - q["lon"] + 180) - 180)
            for name, angle, orb, nature, glyph in ASPECTS:
                o = orb * orb_factor
                if p["key"] in ("node",) or q["key"] in ("node",):
                    o = min(o, 3)
                diff = abs(sep - angle)
                if diff <= o:
                    out.append({"a": p["key"], "a_name": p["name"], "b": q["key"], "b_name": q["name"],
                                "aspect": name, "glyph": glyph, "nature": nature, "angle": angle,
                                "orb": round(diff, 2), "exact": round(1 - diff / o, 3)})
                    break
    out.sort(key=lambda x: x["orb"])
    return out


def balance(points: list[dict]) -> dict:
    """Distribuição por elemento e modalidade (Sol e Lua contam em dobro, como de costume)."""
    weights = {"sun": 2, "moon": 2, "asc": 2}
    el = {"fogo": 0, "terra": 0, "ar": 0, "água": 0}
    mo = {"cardinal": 0, "fixo": 0, "mutável": 0}
    for p in points:
        if p["key"] in ("node", "mc"):
            continue
        w = weights.get(p["key"], 1)
        el[p["element"]] += w
        mo[p["modality"]] += w
    top_el = max(el.values())
    top_mo = max(mo.values())
    return {"elements": el, "modalities": mo,
            "dominant_element": max(el, key=el.get), "dominant_modality": max(mo, key=mo.get),
            "dominant_elements": [k for k, v in el.items() if v == top_el],
            "dominant_modalities": [k for k, v in mo.items() if v == top_mo]}


def natal_chart(dt_utc: datetime, lat: float | None, lon: float | None, name: str = "",
                place: str = "", time_known: bool = True) -> dict:
    """Mapa natal completo. Sem hora conhecida, casas e ascendente são omitidos."""
    if dt_utc.tzinfo is None:
        dt_utc = dt_utc.replace(tzinfo=timezone.utc)
    jd = eph.julian_day(dt_utc)
    pos = eph.positions(jd)
    has_houses = time_known and lat is not None and lon is not None
    hs = eph.houses(jd, lat, lon) if has_houses else None
    cusps = hs["cusps"] if hs else None
    points = [_point(k, v["lon"], cusps, {"retrograde": v["retrograde"], "speed": round(v["speed"], 4)})
              for k, v in pos.items()]
    if hs:
        points.append(_point("asc", hs["asc"], cusps))
        points.append(_point("mc", hs["mc"], cusps))
    chart = {
        "name": name,
        "place": place,
        "datetime_utc": dt_utc.astimezone(timezone.utc).isoformat(),
        "time_known": time_known,
        "points": points,
        "houses": ([{"house": i + 1, "lon": round(c, 4), **sign_of(c)} for i, c in enumerate(cusps)]
                   if cusps else None),
        "house_system": hs["system"] if hs else None,
        "aspects": aspects_between([p for p in points if p["key"] != "mc"]),
        "balance": balance(points),
        "moon_phase": eph.moon_phase(jd),
    }
    chart["summary"] = summarize(chart)
    return chart


def point(chart: dict, key: str) -> dict | None:
    return next((p for p in chart["points"] if p["key"] == key), None)


def summarize(chart: dict) -> str:
    """Resumo em texto do mapa, usado como contexto para o modelo de linguagem."""
    lines = []
    who = chart.get("name") or "Pessoa"
    lines.append(f"Mapa natal de {who}" + (f" ({chart['place']})" if chart.get("place") else ""))
    for p in chart["points"]:
        s = f"- {p['name']}: {p['label']}"
        if p.get("house"):
            s += f", casa {p['house']}"
        if p.get("retrograde"):
            s += " (retrógrado)"
        lines.append(s)
    if not chart["time_known"]:
        lines.append("- Hora de nascimento desconhecida: sem ascendente nem casas; a Lua pode variar alguns graus.")
    b = chart["balance"]
    lines.append("- Elementos: " + ", ".join(f"{k} {v}" for k, v in b["elements"].items())
                 + f" (predomina {b['dominant_element']})")
    lines.append("- Modalidades: " + ", ".join(f"{k} {v}" for k, v in b["modalities"].items()))
    top = chart["aspects"][:10]
    if top:
        lines.append("- Aspectos mais exatos: " + "; ".join(
            f"{a['a_name']} {a['aspect']} {a['b_name']} (orbe {a['orb']}°)" for a in top))
    return "\n".join(lines)


def synastry(c1: dict, c2: dict) -> dict:
    """Aspectos cruzados entre dois mapas e um índice simbólico de afinidade (0–100)."""
    p1 = [p for p in c1["points"] if p["key"] != "mc"]
    p2 = [p for p in c2["points"] if p["key"] != "mc"]
    cross = aspects_between(p1, p2, orb_factor=0.75)
    score_parts = {"harmônico": 0.0, "tenso": 0.0, "neutro": 0.0}
    for a in cross:
        w = 1.0 + (0.6 if a["a"] in PERSONAL else 0) + (0.6 if a["b"] in PERSONAL else 0)
        score_parts[a["nature"]] += w * (0.5 + a["exact"])
    h, t, n = score_parts["harmônico"], score_parts["tenso"], score_parts["neutro"]
    total = h + t + n
    harmony = round(100 * (h + 0.5 * n) / total) if total else 50

    def el_of(c, key):
        p = point(c, key)
        return p["element"] if p else None

    compat = {("fogo", "ar"), ("terra", "água")}

    def pair(e1, e2):
        if not e1 or not e2:
            return None
        if e1 == e2:
            return "mesmo elemento"
        return "complementares" if (e1, e2) in compat or (e2, e1) in compat else "desafiadores"

    elements = {k: {"p1": el_of(c1, k), "p2": el_of(c2, k), "relation": pair(el_of(c1, k), el_of(c2, k))}
                for k in ("sun", "moon", "venus", "mars", "asc")}
    result = {
        "names": [c1.get("name") or "Pessoa 1", c2.get("name") or "Pessoa 2"],
        "aspects": cross,
        "harmony": harmony,
        "counts": {k: sum(1 for a in cross if a["nature"] == k) for k in ("harmônico", "tenso", "neutro")},
        "elements": elements,
    }
    lines = [f"Sinastria entre {result['names'][0]} e {result['names'][1]}",
             f"- Índice simbólico de harmonia: {harmony}/100 "
             f"({result['counts']['harmônico']} aspectos harmônicos, {result['counts']['tenso']} tensos, "
             f"{result['counts']['neutro']} conjunções)"]
    for k, v in elements.items():
        if v["relation"]:
            lines.append(f"- {eph_name(k)}: {v['p1']} × {v['p2']} ({v['relation']})")
    lines.append("- Aspectos cruzados mais exatos: " + "; ".join(
        f"{a['a_name']} de {result['names'][0]} {a['aspect']} {a['b_name']} de {result['names'][1]} (orbe {a['orb']}°)"
        for a in cross[:12]))
    result["summary"] = "\n".join(lines)
    return result


def eph_name(key: str) -> str:
    return BODY_INFO[key][0]


def sky_now(when: datetime | None = None, natal: dict | None = None) -> dict:
    """Posições atuais, fase da Lua, retrógrados e trânsitos sobre um mapa natal (opcional)."""
    when = when or datetime.now(timezone.utc)
    jd = eph.julian_day(when)
    pos = eph.positions(jd)
    points = [_point(k, v["lon"], None, {"retrograde": v["retrograde"], "speed": round(v["speed"], 4)})
              for k, v in pos.items()]
    phase = eph.moon_phase(jd)
    result = {
        "datetime_utc": when.astimezone(timezone.utc).isoformat(),
        "points": points,
        "moon_phase": phase,
        "retrogrades": [p["name"] for p in points if p.get("retrograde")],
        "aspects": aspects_between([p for p in points if p["key"] != "node"], orb_factor=0.6),
        "transits": None,
    }
    if natal:
        slow = [p for p in points if p["key"] not in ("moon", "node")]
        targets = [p for p in natal["points"] if p["key"] in PERSONAL]
        tr = aspects_between(slow, targets, orb_factor=0.35)
        result["transits"] = tr[:12]
    lines = [f"Céu em {result['datetime_utc'][:16].replace('T', ' ')} UTC",
             f"- Fase da Lua: {phase['name']} ({round(phase['illumination'] * 100)}% iluminada)"]
    for p in points:
        lines.append(f"- {p['name']}: {p['label']}" + (" (retrógrado)" if p.get("retrograde") else ""))
    if result["aspects"]:
        lines.append("- Aspectos no céu: " + "; ".join(
            f"{a['a_name']} {a['aspect']} {a['b_name']}" for a in result["aspects"][:8]))
    if result["transits"]:
        lines.append("- Trânsitos sobre o mapa natal: " + "; ".join(
            f"{a['a_name']} em trânsito {a['aspect']} {a['b_name']} natal (orbe {a['orb']}°)"
            for a in result["transits"]))
    result["summary"] = "\n".join(lines)
    return result
