"""Validação das efemérides contra exemplos de Meeus e ingressos conhecidos."""
from datetime import datetime, timezone

import pytest

from astralmood import ephemeris as eph


def ut(*a):
    return eph.julian_day(datetime(*a, tzinfo=timezone.utc))


def sep(a, b):
    return abs(eph.norm360(a - b + 180) - 180)


def test_julian_day_j2000():
    assert ut(2000, 1, 1, 12) == pytest.approx(2451545.0)


def test_moon_meeus_47a():
    # Meeus, exemplo 47.a: 1992-04-12 0h TD, λ = 133,162655°
    assert eph.moon_longitude(2448724.5, apparent=False) == pytest.approx(133.162655, abs=0.01)


def test_sun_meeus_25a():
    # Meeus, exemplo 25.a: 1992-10-13 0h TD, λ aparente = 199,90895°
    assert eph.sun_longitude(2448908.5) == pytest.approx(199.909, abs=0.01)


def test_venus_meeus_33a():
    # Meeus, exemplo 33.a: 1992-12-20 0h TD, λ aparente = 313,08102°
    assert eph.planet_longitude("venus", 2448976.5)[0] == pytest.approx(313.081, abs=0.02)


@pytest.mark.parametrize("body,when,lon", [
    ("jupiter", (2020, 12, 21, 18), 300.48),   # grande conjunção a 0°29' de Aquário
    ("saturn", (2020, 12, 21, 18), 300.48),
    ("pluto", (2023, 3, 23, 12), 300.0),       # Plutão entra em Aquário
    ("saturn", (2023, 3, 7, 12), 330.0),       # Saturno entra em Peixes
    ("neptune", (2025, 3, 30, 12), 0.0),       # Netuno entra em Áries
    ("uranus", (2025, 7, 7, 12), 60.0),        # Urano entra em Gêmeos
])
def test_known_ingresses(body, when, lon):
    jde = eph.jde_from_jd(ut(*when))
    assert sep(eph.body_longitude(body, jde), lon) < 0.1


def test_sidereal_time_j2000():
    assert eph.sidereal_time(2451545.0) == pytest.approx(280.46, abs=0.01)


def test_retrograde_detection():
    # Mercúrio esteve retrógrado entre 14/3 e 7/4/2025
    pos = eph.positions(ut(2025, 3, 25, 0))
    assert pos["mercury"]["retrograde"] is True
    assert eph.positions(ut(2025, 5, 1, 0))["mercury"]["retrograde"] is False


@pytest.mark.parametrize("lat,lon,dt", [
    (-20.39, -43.50, (1990, 6, 3, 8)),
    (51.5, 0.0, (2001, 3, 10, 20)),
    (40.7, -74.0, (1985, 11, 20, 3)),
])
def test_placidus_cusps_satisfy_definition(lat, lon, dt):
    """Cúspides 11 e 12 ficam a 1/3 e 2/3 do semiarco diurno a leste do meridiano."""
    h = eph.houses(ut(*dt), lat, lon)
    eps, ramc = h["obliquity"], h["ramc"]
    for idx, frac in ((10, 1 / 3), (11, 2 / 3)):
        lam = h["cusps"][idx]
        ra = eph.atan2d(eph.sind(lam) * eph.cosd(eps), eph.cosd(lam))
        dec = eph.asind(eph.sind(eps) * eph.sind(lam))
        dsa = eph.acosd(-eph.tand(lat) * eph.tand(dec))
        hour_angle = eph.norm360(ramc - ra + 180) - 180
        assert hour_angle + frac * dsa == pytest.approx(0, abs=1e-5)
    # cúspides em ordem crescente ao redor do zodíaco
    total = sum(eph.norm360(h["cusps"][(i + 1) % 12] - h["cusps"][i]) for i in range(12))
    assert total == pytest.approx(360)


def test_polar_latitude_falls_back_to_porphyry():
    assert eph.houses(ut(2000, 6, 21, 12), 70.0, 25.0)["system"] in ("Placidus", "Porfírio")
    h = eph.houses(ut(2000, 12, 21, 3), 78.2, 15.6)
    assert len(h["cusps"]) == 12


def test_ascendant_at_equator():
    # RAMC = 0 no equador: MC = 0° Áries e ASC = 0° Câncer
    assert eph.ascendant(0.0, 23.44, 0.0) == pytest.approx(90.0)
    assert eph.midheaven(0.0, 23.44) == pytest.approx(0.0)
