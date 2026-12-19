"""Efemérides em Python puro, sem dependências externas.

Precisão: frações de grau para Sol, Lua e planetas entre 1800 e 2050, o
suficiente para dizer signo, grau e casa de cada ponto do mapa.

Fontes dos algoritmos:
- Planetas: elementos keplerianos aproximados de E. M. Standish (JPL),
  "Keplerian Elements for Approximate Positions of the Major Planets",
  tabela válida de 1800 a 2050.
- Lua, nutação, obliquidade, tempo sideral e Sol aparente:
  J. Meeus, "Astronomical Algorithms", 2ª ed. (caps. 12, 22, 25, 47).
"""
from __future__ import annotations

import math
from datetime import datetime, timezone

DEG = math.pi / 180.0


def norm360(x: float) -> float:
    x = math.fmod(x, 360.0)
    return x + 360.0 if x < 0 else x


def sind(x: float) -> float:
    return math.sin(x * DEG)


def cosd(x: float) -> float:
    return math.cos(x * DEG)


def tand(x: float) -> float:
    return math.tan(x * DEG)


def atan2d(y: float, x: float) -> float:
    return math.atan2(y, x) / DEG


def asind(x: float) -> float:
    return math.asin(max(-1.0, min(1.0, x))) / DEG


def acosd(x: float) -> float:
    return math.acos(max(-1.0, min(1.0, x))) / DEG


# --------------------------------------------------------------------- tempo
def julian_day(dt: datetime) -> float:
    """Dia juliano (UT) de um datetime. Datetimes sem fuso são tratados como UTC."""
    if dt.tzinfo is not None:
        dt = dt.astimezone(timezone.utc)
    y, m = dt.year, dt.month
    d = dt.day + (dt.hour + (dt.minute + (dt.second + dt.microsecond / 1e6) / 60.0) / 60.0) / 24.0
    if m <= 2:
        y -= 1
        m += 12
    a = y // 100
    b = 2 - a + a // 4
    return math.floor(365.25 * (y + 4716)) + math.floor(30.6001 * (m + 1)) + d + b - 1524.5


def delta_t(year: float) -> float:
    """ΔT = TT − UT em segundos (polinômios de Espenak & Meeus)."""
    t = year - 2000
    if year < 1900:
        u = (year - 1860)
        return 7.62 + 0.5737 * u - 0.251754 * u**2 + 0.01680668 * u**3 - 0.0004473624 * u**4 + u**5 / 233174
    if year < 1920:
        u = year - 1900
        return -2.79 + 1.494119 * u - 0.0598939 * u**2 + 0.0061966 * u**3 - 0.000197 * u**4
    if year < 1941:
        u = year - 1920
        return 21.20 + 0.84493 * u - 0.076100 * u**2 + 0.0020936 * u**3
    if year < 1961:
        u = year - 1950
        return 29.07 + 0.407 * u - u**2 / 233 + u**3 / 2547
    if year < 1986:
        u = year - 1975
        return 45.45 + 1.067 * u - u**2 / 260 - u**3 / 718
    if year < 2005:
        return 63.86 + 0.3345 * t - 0.060374 * t**2 + 0.0017275 * t**3 + 0.000651814 * t**4 + 0.00002373599 * t**5
    if year < 2050:
        return 62.92 + 0.32217 * t + 0.005589 * t**2
    u = (year - 1820) / 100
    return -20 + 32 * u**2 - 0.5628 * (2150 - year)


def jde_from_jd(jd: float) -> float:
    year = 2000.0 + (jd - 2451545.0) / 365.25
    return jd + delta_t(year) / 86400.0


def centuries(jde: float) -> float:
    return (jde - 2451545.0) / 36525.0


# ------------------------------------------------------- nutação e obliquidade
def nutation(T: float) -> tuple[float, float]:
    """(Δψ, Δε) em graus, série curta de Meeus (precisão ~0,5")."""
    omega = 125.04452 - 1934.136261 * T
    L = 280.4665 + 36000.7698 * T
    Lp = 218.3165 + 481267.8813 * T
    dpsi = -17.20 * sind(omega) - 1.32 * sind(2 * L) - 0.23 * sind(2 * Lp) + 0.21 * sind(2 * omega)
    deps = 9.20 * cosd(omega) + 0.57 * cosd(2 * L) + 0.10 * cosd(2 * Lp) - 0.09 * cosd(2 * omega)
    return dpsi / 3600.0, deps / 3600.0


def mean_obliquity(T: float) -> float:
    return 23.0 + 26.0 / 60 + (21.448 - 46.8150 * T - 0.00059 * T**2 + 0.001813 * T**3) / 3600.0


def true_obliquity(T: float) -> float:
    return mean_obliquity(T) + nutation(T)[1]


# --------------------------------------------------------------- planetas
# (a, e, I, L, varpi, Omega) e suas taxas por século juliano (J2000, eclíptica J2000)
ELEMENTS = {
    "mercury": ((0.38709927, 0.20563593, 7.00497902, 252.25032350, 77.45779628, 48.33076593),
                (0.00000037, 0.00001906, -0.00594749, 149472.67411175, 0.16047689, -0.12534081)),
    "venus": ((0.72333566, 0.00677672, 3.39467605, 181.97909950, 131.60246718, 76.67984255),
              (0.00000390, -0.00004107, -0.00078890, 58517.81538729, 0.00268329, -0.27769418)),
    "earth": ((1.00000261, 0.01671123, -0.00001531, 100.46457166, 102.93768193, 0.0),
              (0.00000562, -0.00004392, -0.01294668, 35999.37244981, 0.32327364, 0.0)),
    "mars": ((1.52371034, 0.09339410, 1.84969142, -4.55343205, -23.94362959, 49.55953891),
             (0.00001847, 0.00007882, -0.00813131, 19140.30268499, 0.44441088, -0.29257343)),
    "jupiter": ((5.20288700, 0.04838624, 1.30439695, 34.39644051, 14.72847983, 100.47390909),
                (-0.00011607, -0.00013253, -0.00183714, 3034.74612775, 0.21252668, 0.20469106)),
    "saturn": ((9.53667594, 0.05386179, 2.48599187, 49.95424423, 92.59887831, 113.66242448),
               (-0.00125060, -0.00050991, 0.00193609, 1222.49362201, -0.41897216, -0.28867794)),
    "uranus": ((19.18916464, 0.04725744, 0.77263783, 313.23810451, 170.95427630, 74.01692503),
               (-0.00196176, -0.00004397, -0.00242939, 428.48202785, 0.40805281, 0.04240589)),
    "neptune": ((30.06992276, 0.00859048, 1.77004347, -55.12002969, 44.96476227, 131.78422574),
                (0.00026291, 0.00005105, 0.00035372, 218.45945325, -0.32241464, -0.00508664)),
    "pluto": ((39.48211675, 0.24882730, 17.14001206, 238.92903833, 224.06891629, 110.30393684),
              (-0.00031596, 0.00005170, 0.00004818, 145.20780515, -0.04062942, -0.01183482)),
}


def _kepler(M: float, e: float) -> float:
    """Resolve a equação de Kepler (graus) por Newton."""
    Mr = math.radians(norm360(M + 180.0) - 180.0)
    E = Mr + e * math.sin(Mr)
    for _ in range(30):
        dE = (E - e * math.sin(E) - Mr) / (1 - e * math.cos(E))
        E -= dE
        if abs(dE) < 1e-12:
            break
    return E


def heliocentric(body: str, T: float) -> tuple[float, float, float]:
    """Posição heliocêntrica retangular (UA), eclíptica e equinócio J2000."""
    base, rate = ELEMENTS[body]
    a, e, I, L, varpi, Om = (b + r * T for b, r in zip(base, rate))
    w = varpi - Om
    E = _kepler(L - varpi, e)
    xp = a * (math.cos(E) - e)
    yp = a * math.sqrt(1 - e * e) * math.sin(E)
    cw, sw, cO, sO, cI, sI = cosd(w), sind(w), cosd(Om), sind(Om), cosd(I), sind(I)
    x = (cw * cO - sw * sO * cI) * xp + (-sw * cO - cw * sO * cI) * yp
    y = (cw * sO + sw * cO * cI) * xp + (-sw * sO + cw * cO * cI) * yp
    z = (sw * sI) * xp + (cw * sI) * yp
    return x, y, z


def precession_lon(T: float) -> float:
    """Precessão geral em longitude de J2000 até a data (graus)."""
    return (5029.0966 * T + 1.11113 * T**2) / 3600.0


LIGHT_DAYS_PER_AU = 0.0057755183


def planet_longitude(body: str, jde: float) -> tuple[float, float, float]:
    """(longitude aparente, latitude, distância geocêntrica em UA) de um planeta."""
    T = centuries(jde)
    ex, ey, ez = heliocentric("earth", T)
    dist = 1.0
    px = py = pz = 0.0
    for _ in range(2):  # correção de tempo-luz
        Tp = centuries(jde - dist * LIGHT_DAYS_PER_AU)
        px, py, pz = heliocentric(body, Tp)
        dx, dy, dz = px - ex, py - ey, pz - ez
        dist = math.sqrt(dx * dx + dy * dy + dz * dz)
    lon = atan2d(dy, dx)
    lat = asind(dz / dist)
    lon += precession_lon(T) + nutation(T)[0]
    return norm360(lon), lat, dist


def sun_longitude(jde: float) -> float:
    """Longitude aparente do Sol (Meeus, cap. 25, precisão ~0,01°)."""
    T = centuries(jde)
    L0 = 280.46646 + 36000.76983 * T + 0.0003032 * T**2
    M = 357.52911 + 35999.05029 * T - 0.0001537 * T**2
    C = ((1.914602 - 0.004817 * T - 0.000014 * T**2) * sind(M)
         + (0.019993 - 0.000101 * T) * sind(2 * M) + 0.000289 * sind(3 * M))
    true_lon = L0 + C
    omega = 125.04 - 1934.136 * T
    return norm360(true_lon - 0.00569 - 0.00478 * sind(omega))


# ------------------------------------------------------------------- Lua
# (D, M, M', F, coeficiente em 1e-6 graus) — principais termos da tabela 47.A
MOON_TERMS = [
    (0, 0, 1, 0, 6288774), (2, 0, -1, 0, 1274027), (2, 0, 0, 0, 658314), (0, 0, 2, 0, 213618),
    (0, 1, 0, 0, -185116), (0, 0, 0, 2, -114332), (2, 0, -2, 0, 58793), (2, -1, -1, 0, 57066),
    (2, 0, 1, 0, 53322), (2, -1, 0, 0, 45758), (0, 1, -1, 0, -40923), (1, 0, 0, 0, -34720),
    (0, 1, 1, 0, -30383), (2, 0, 0, -2, 15327), (0, 0, 1, 2, -12528), (0, 0, 1, -2, 10980),
    (4, 0, -1, 0, 10675), (0, 0, 3, 0, 10034), (4, 0, -2, 0, 8548), (2, 1, -1, 0, -7888),
    (2, 1, 0, 0, -6766), (1, 0, -1, 0, -5163), (1, 1, 0, 0, 4987), (2, -1, 1, 0, 4036),
    (2, 0, 2, 0, 3994), (4, 0, 0, 0, 3861), (2, 0, -3, 0, 3665), (0, 1, -2, 0, -2689),
    (2, 0, -1, 2, -2602), (2, -1, -2, 0, 2390), (1, 0, 1, 0, -2348), (2, -2, 0, 0, 2236),
    (0, 1, 2, 0, -2120), (0, 2, 0, 0, -2069), (2, -2, -1, 0, 2048), (2, 0, 1, -2, -1773),
    (2, 0, 0, 2, -1595), (4, -1, -1, 0, 1215), (0, 0, 2, 2, -1110), (3, 0, -1, 0, -892),
    (2, 1, 1, 0, -810), (4, -1, -2, 0, 759), (0, 2, -1, 0, -713), (2, 2, -1, 0, -700),
    (2, 1, -2, 0, 691), (2, -1, 0, -2, 596), (4, 0, 1, 0, 549), (0, 0, 4, 0, 537),
    (4, -1, 0, 0, 520), (1, 0, -2, 0, -487),
]


def moon_longitude(jde: float, apparent: bool = True) -> float:
    T = centuries(jde)
    Lp = 218.3164477 + 481267.88123421 * T - 0.0015786 * T**2 + T**3 / 538841 - T**4 / 65194000
    D = 297.8501921 + 445267.1114034 * T - 0.0018819 * T**2 + T**3 / 545868 - T**4 / 113065000
    M = 357.5291092 + 35999.0502909 * T - 0.0001536 * T**2 + T**3 / 24490000
    Mp = 134.9633964 + 477198.8675055 * T + 0.0087414 * T**2 + T**3 / 69699 - T**4 / 14712000
    F = 93.2720950 + 483202.0175233 * T - 0.0036539 * T**2 - T**3 / 3526000 + T**4 / 863310000
    A1 = 119.75 + 131.849 * T
    A2 = 53.09 + 479264.290 * T
    E = 1 - 0.002516 * T - 0.0000074 * T**2
    s = 0.0
    for d, m, mp, f, c in MOON_TERMS:
        k = c * (E ** abs(m))
        s += k * sind(d * D + m * M + mp * Mp + f * F)
    s += 3958 * sind(A1) + 1962 * sind(Lp - F) + 318 * sind(A2)
    lon = Lp + s / 1e6
    if apparent:
        lon += nutation(T)[0]
    return norm360(lon)


def mean_node(jde: float) -> float:
    T = centuries(jde)
    return norm360(125.0445479 - 1934.1362891 * T + 0.0020754 * T**2 + T**3 / 467441)


# ----------------------------------------------------- tempo sideral e eixos
def sidereal_time(jd_ut: float) -> float:
    """Tempo sideral aparente em Greenwich (graus)."""
    T = (jd_ut - 2451545.0) / 36525.0
    gmst = 280.46061837 + 360.98564736629 * (jd_ut - 2451545.0) + 0.000387933 * T**2 - T**3 / 38710000
    jde = jde_from_jd(jd_ut)
    Te = centuries(jde)
    dpsi, _ = nutation(Te)
    return norm360(gmst + dpsi * cosd(true_obliquity(Te)))


def ecliptic_from_ra(ra: float, eps: float) -> float:
    """Longitude do ponto da eclíptica com ascensão reta `ra`."""
    return norm360(atan2d(sind(ra), cosd(ra) * cosd(eps)))


def midheaven(ramc: float, eps: float) -> float:
    return ecliptic_from_ra(ramc, eps)


def ascendant(ramc: float, eps: float, lat: float) -> float:
    return norm360(atan2d(cosd(ramc), -(sind(eps) * tand(lat) + cosd(eps) * sind(ramc))))


def _placidus_cusp(ramc: float, eps: float, lat: float, frac: float, above: bool) -> float | None:
    """Cúspide Placidus por iteração. frac = 1/3 ou 2/3 do semiarco."""
    ra = ramc + (90.0 * frac if above else 180.0 - 90.0 * (1 - frac))
    for _ in range(50):
        lon = ecliptic_from_ra(ra, eps)
        dec = asind(sind(eps) * sind(lon))
        x = -tand(lat) * tand(dec)
        if abs(x) > 1:
            return None
        dsa = acosd(x)  # semiarco diurno
        if above:
            new = ramc + frac * dsa
        else:
            nsa = 180.0 - dsa
            new = ramc + 180.0 - frac * nsa
        if abs(norm360(new - ra + 180) - 180) < 1e-9:
            ra = new
            break
        ra = new
    return ecliptic_from_ra(ra, eps)


def houses(jd_ut: float, lat: float, lon: float) -> dict:
    """Ascendente, Meio do Céu e 12 cúspides (Placidus; Porfírio acima de 66° de latitude)."""
    jde = jde_from_jd(jd_ut)
    eps = true_obliquity(centuries(jde))
    ramc = norm360(sidereal_time(jd_ut) + lon)
    mc = midheaven(ramc, eps)
    asc = ascendant(ramc, eps, lat)
    system = "Placidus"
    cusps = [0.0] * 12
    cusps[0], cusps[9] = asc, mc
    c11 = _placidus_cusp(ramc, eps, lat, 1 / 3, True)
    c12 = _placidus_cusp(ramc, eps, lat, 2 / 3, True)
    c2 = _placidus_cusp(ramc, eps, lat, 2 / 3, False)
    c3 = _placidus_cusp(ramc, eps, lat, 1 / 3, False)
    if None in (c11, c12, c2, c3):
        system = "Porfírio"
        q1 = norm360(asc - mc)  # arco MC → ASC
        q2 = 180.0 - q1         # arco ASC → IC
        c11, c12 = mc + q1 / 3, mc + 2 * q1 / 3
        c2, c3 = asc + q2 / 3, asc + 2 * q2 / 3
    cusps[10], cusps[11], cusps[1], cusps[2] = c11, c12, c2, c3
    for i in (0, 1, 2, 9, 10, 11):
        cusps[(i + 6) % 12] = cusps[i] + 180.0
    return {"asc": norm360(asc), "mc": norm360(mc), "cusps": [norm360(c) for c in cusps],
            "system": system, "ramc": ramc, "obliquity": eps}


def house_of(lon: float, cusps: list[float]) -> int:
    for i in range(12):
        start, end = cusps[i], cusps[(i + 1) % 12]
        span = norm360(end - start)
        if norm360(lon - start) < span:
            return i + 1
    return 12


# ---------------------------------------------------------- todos os corpos
BODIES = ["sun", "moon", "mercury", "venus", "mars", "jupiter", "saturn",
          "uranus", "neptune", "pluto", "node"]


def body_longitude(body: str, jde: float) -> float:
    if body == "sun":
        return sun_longitude(jde)
    if body == "moon":
        return moon_longitude(jde)
    if body == "node":
        return mean_node(jde)
    return planet_longitude(body, jde)[0]


def positions(jd_ut: float) -> dict[str, dict]:
    """Longitude, velocidade diária e retrogradação de cada corpo."""
    jde = jde_from_jd(jd_ut)
    out = {}
    for b in BODIES:
        lon = body_longitude(b, jde)
        h = 0.25
        speed = (norm360(body_longitude(b, jde + h) - body_longitude(b, jde - h) + 180) - 180) / (2 * h)
        out[b] = {"lon": lon, "speed": speed, "retrograde": speed < 0 and b not in ("sun", "moon", "node")}
    return out


def moon_phase(jd_ut: float) -> dict:
    jde = jde_from_jd(jd_ut)
    elong = norm360(moon_longitude(jde) - sun_longitude(jde))
    illum = (1 - cosd(elong)) / 2
    names = ["Lua Nova", "Lua Crescente", "Quarto Crescente", "Crescente Gibosa",
             "Lua Cheia", "Minguante Gibosa", "Quarto Minguante", "Lua Minguante"]
    idx = int(((elong + 22.5) % 360) // 45)
    return {"elongation": elong, "illumination": illum, "name": names[idx], "waxing": elong < 180}
