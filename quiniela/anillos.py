"""Los anillos del final de la temporada: entre más abajo en la tabla, menos quilates.

Ocho dibujos en SVG, todos en la misma caja de 240 × 252: oro con diamantes, plata con
zafiros y bronce con topacios para quien cobra; de fantasía, de maquinita, de dulce, la
anilla de un refresco y el alambrito del pan de caja para los demás. El último lugar se
lleva el alambrito.

Van en curvas y polígonos, sin letras de ninguna fuente: se ven igual en la página que
dentro de la imagen para compartir, donde el navegador no carga fuentes.

Los identificadores de cada dibujo terminan en ``@``. La página cambia esa arroba por
algo distinto cada vez que pone un anillo: el mismo sale varias veces en una pantalla y
dos degradados no se pueden llamar igual.
"""

from __future__ import annotations

import math

from . import campo, marca

__all__ = ["CAJA", "NIVELES", "anillos"]

#: Ancho y alto de todos los dibujos.
CAJA = (240, 252)
#: De arriba para abajo. Los tres primeros son de quien cobra.
NIVELES = ("oro", "plata", "bronce", "fantasia", "maquinita", "dulce", "refresco", "alambrito")

#: El cojín de la corona es una superelipse de grado 3.1. En curvas de Bézier son dos por
#: cuadrante, y con estas palancas se separan de la curva exacta menos de 0.02 px.
_GRADO = 3.1
_PUNTA, _PALANCA_LADO, _PALANCA_ESQUINA = 0.5 ** (1 / _GRADO), 0.28, 0.203

_METALES = {
    "oro": {"luz": "#fffbe0", "claro": "#ffe27a", "medio": "#e9ae1c", "hondo": "#9a6406", "sombra": "#4d2f00", "filo": "#fff3b8"},
    "plata": {"luz": "#fff", "claro": "#e8eff5", "medio": "#a9b6c3", "hondo": "#5e6b78", "sombra": "#262e36", "filo": "#fff"},
    "bronce": {"luz": "#fff0de", "claro": "#f6b987", "medio": "#c9743a", "hondo": "#7b3f17", "sombra": "#381a06", "filo": "#ffd9b8"},
}
#: Las seis caras de cada piedra, de la más clara a su orilla.
_PIEDRAS = {
    "oro": ("#fff", "#e6f1fb", "#b7cbe0", "#7f98b4", "#f8fcff", "#4c6078"),       # diamante
    "plata": ("#eaf2ff", "#8db4ff", "#3f74e6", "#1c3f9e", "#c9dcff", "#0d1f57"),  # zafiro
    "bronce": ("#fff6df", "#ffd27a", "#f39a1e", "#ad5a08", "#ffe9bd", "#5c2c02"),  # topacio
}
_ESMALTES = {"oro": ("#12774a", "#063a22"), "plata": ("#1f4f93", "#0a1f45"), "bronce": ("#7d1f33", "#320812")}
#: Lo que llevan grabado. Con partidos por jugar nadie es campeón todavía, y el anillo lo dice.
_LETREROS = {"oro": "CAMPEÓN", "plata": "SUBCAMPEÓN", "bronce": "TERCERO"}
_POR_AHORA = "HASTA AHORA"


# --- geometría ---------------------------------------------------------------


def _n(valor: float) -> str:
    """Un decimal y sin ceros de sobra."""
    texto = f"{valor:.1f}".rstrip("0").rstrip(".")
    return "0" if texto in ("-0", "") else texto


def _poligono(puntos) -> str:
    return "M" + "L".join(f"{_n(x)} {_n(y)}" for x, y in puntos) + "Z"


def _cojin(cx: float, cy: float, a: float, b: float) -> str:
    """El contorno del cojín centrado en (cx, cy), de 2a × 2b."""
    k, lado, esquina = _PUNTA, _PALANCA_LADO, _PALANCA_ESQUINA
    # Del eje a la esquina y de la esquina al otro eje; los otros tres cuadrantes son espejos.
    ida = [(1, lado), (k + esquina, k - esquina), (k, k), (k - esquina, k + esquina), (lado, 1), (0, 1)]
    vuelta = [(k - esquina, k + esquina), (k + esquina, k - esquina), (1, lado)]
    vuelta = [(lado, 1), (k - esquina, k + esquina), (k, k), (k + esquina, k - esquina), (1, lado), (1, 0)]
    puntos = (
        ida
        + [(-x, y) for x, y in vuelta]
        + [(-x, -y) for x, y in ida]
        + [(x, -y) for x, y in vuelta]
    )
    return f"M{_n(cx + a)} {_n(cy)}C" + " ".join(f"{_n(cx + a * x)} {_n(cy + b * y)}" for x, y in puntos) + "Z"


def _alrededor(cx: float, cy: float, a: float, b: float, cuantos: int) -> list[tuple[float, float]]:
    """Puntos repartidos a la misma distancia sobre el cojín: ahí van las piedras."""
    pasos = 720
    borde = []
    for i in range(pasos + 1):
        t = 2 * math.pi * i / pasos
        c, s = math.cos(t), math.sin(t)
        borde.append((cx + a * math.copysign(abs(c) ** (2 / _GRADO), c), cy + b * math.copysign(abs(s) ** (2 / _GRADO), s)))
    avance = [0.0]
    for p, q in zip(borde, borde[1:]):
        avance.append(avance[-1] + math.dist(p, q))
    salida, j = [], 1
    for i in range(cuantos):
        distancia = (i + 0.5) / cuantos * avance[-1]
        while avance[j] < distancia:
            j += 1
        u = (distancia - avance[j - 1]) / ((avance[j] - avance[j - 1]) or 1)
        (x0, y0), (x1, y1) = borde[j - 1], borde[j]
        salida.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u))
    return salida


def _aligerar(puntos: list[tuple[float, float]], holgura: float) -> list[tuple[float, float]]:
    """Quita los puntos que casi no mueven el contorno (Ramer, Douglas y Peucker)."""
    if len(puntos) < 3:
        return puntos
    (x0, y0), (x1, y1) = puntos[0], puntos[-1]
    largo = math.hypot(x1 - x0, y1 - y0)
    lejos, donde = 0.0, 0
    for i in range(1, len(puntos) - 1):
        x, y = puntos[i]
        d = abs((x1 - x0) * (y0 - y) - (x0 - x) * (y1 - y0)) / largo if largo else math.hypot(x - x0, y - y0)
        if d > lejos:
            lejos, donde = d, i
    if lejos <= holgura:
        return [puntos[0], puntos[-1]]
    return _aligerar(puntos[: donde + 1], holgura)[:-1] + _aligerar(puntos[donde:], holgura)


_TILDES = {"Á": "A", "É": "E", "Í": "I", "Ó": "O", "Ú": "U"}


def _en_arco(texto: str, cx: float, cy: float, radio: float, alto: float, *, arriba: bool) -> str:
    """El texto parado sobre un arco (o colgado de él), con los contornos de la letra del portal."""
    escala = alto / campo.ALTO_CAP
    letras, x = [], 0.0
    for letra in texto:
        if letra == " ":
            x += 230 * escala
            continue
        base = _TILDES.get(letra, letra)
        avance, partes = campo.contornos(base)
        ancho = avance * escala
        polis = []
        for parte in partes:
            puntos = [(gx * escala, -gy * escala) for gx, gy in parte]
            mitad = len(puntos) // 2
            # Cerrado: se aligera por mitades para no perder las dos esquinas de las orillas.
            polis.append(_aligerar(puntos[: mitad + 1], 0.05)[:-1] + _aligerar(puntos[mitad:], 0.05))
        if base != letra:
            m = ancho / 2
            polis.append([(m - 0.02 * alto, -1.05 * alto), (m + 0.13 * alto, -1.05 * alto),
                          (m + 0.24 * alto, -1.25 * alto), (m + 0.06 * alto, -1.25 * alto)])
        letras.append((polis, x + ancho / 2, ancho / 2))
        x += ancho + 90 * escala
    total = x - 90 * escala
    sentido = -1 if arriba else 1
    trazos = []
    for polis, centro, medio in letras:
        angulo = -sentido * (centro - total / 2) / radio
        seno, coseno = math.sin(angulo), math.cos(angulo)
        for poli in polis:
            girado = []
            for px, py in poli:
                lx, r = px - medio, radio + sentido * py
                if arriba:
                    girado.append((cx + seno * r + coseno * lx, cy - coseno * r + seno * lx))
                else:
                    girado.append((cx - seno * r + coseno * lx, cy + coseno * r - seno * -lx * -1))
            trazos.append(_poligono(girado))
    return "".join(trazos)


def _degradado(ident: str, eje: str, paradas) -> str:
    return (f'<linearGradient id="{ident}" {eje}>'
            + "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in paradas) + "</linearGradient>")


def _destello(x: float, y: float, r: float, fuerza: float = 0.95) -> str:
    puntos = []
    for i in range(8):
        largo = r if i % 2 == 0 else r * 0.13
        puntos.append((x + largo * math.cos(math.pi / 4 * i), y + largo * math.sin(math.pi / 4 * i)))
    return f'<path d="{_poligono(puntos)}" fill="#fff" opacity="{fuerza}"/>'


def _dibujo(cuerpo: str) -> str:
    ancho, alto = CAJA
    return f'<svg class="anillo" viewBox="0 0 {ancho} {alto}" aria-hidden="true" focusable="false">{cuerpo}</svg>'


# --- los de quien cobra ------------------------------------------------------


def _piedra(caras: tuple[str, ...], radio: float = 7.3) -> str:
    """Un brillante redondo visto de arriba. Va una vez en los `defs` y se repite con <use>."""
    a, b, c, d, e, orilla = caras
    vuelta = [(radio * math.cos(math.radians(22.5 * i)), radio * math.sin(math.radians(22.5 * i))) for i in range(16)]
    mesa = [(0.55 * radio * math.cos(math.radians(22.5 + 45 * i)), 0.55 * radio * math.sin(math.radians(22.5 + 45 * i)))
            for i in range(8)]
    luces = (a, c, e, b, d, b, a, c, b, d, e, c, a, b, c, d)
    # Las caras del mismo tono van juntas: un trazo por color en lugar de uno por cara.
    tonos: dict[str, list[str]] = {}
    for i in range(8):
        uno, dos, tres = vuelta[2 * i], vuelta[2 * i + 1], vuelta[(2 * i + 2) % 16]
        tonos.setdefault(luces[2 * i], []).append(_poligono((mesa[i], uno, dos)))
        tonos.setdefault(luces[2 * i + 1], []).append(_poligono((mesa[i], dos, tres)))
        tonos.setdefault((b, a, d, e)[i % 4], []).append(_poligono((mesa[i - 1], mesa[i], uno)))
    dibujo = f'<g id="g@"><circle r="{_n(radio * 1.06)}" fill="{orilla}"/><circle r="{_n(radio)}" fill="{c}"/>'
    dibujo += "".join(f'<path d="{"".join(trazos)}" fill="{color}"/>' for color, trazos in tonos.items())
    dibujo += f'<path d="{_poligono(mesa)}" fill="{e}"/>'
    dibujo += f'<path d="{_poligono((mesa[3], mesa[4], mesa[5], (0, 0)))}" fill="{a}"/>'
    dibujo += f'<path d="{_poligono((mesa[0], mesa[1], (0, 0)))}" fill="{b}"/></g>'
    return dibujo


def _de_campeon(metal: str, anio: int, letrero: str) -> str:
    """El anillo de campeonato: aro, hombros con piedras, corona, canal de 32 piedras y esmalte."""
    m = _METALES[metal]
    claro_esmalte, hondo_esmalte = _ESMALTES[metal]
    cx, cy = 120, 98
    de_lado, en_esquina = 'x1="0" x2="1"', 'x1="0" x2="1" y1="0" y2="1"'
    dentro = _cojin(cx, cy, 64.5, 47.5)
    s = "<defs>" + _piedra(_PIEDRAS[metal])
    s += _degradado("a@", en_esquina, ((0, m["luz"]), (.16, m["claro"]), (.36, m["medio"]), (.5, m["hondo"]),
                                      (.62, m["claro"]), (.78, m["medio"]), (1, m["hondo"])))
    s += _degradado("b@", de_lado, ((0, m["sombra"]), (.1, m["hondo"]), (.24, m["claro"]), (.34, m["luz"]), (.48, m["medio"]),
                                   (.68, m["hondo"]), (.84, m["claro"]), (1, m["sombra"])))
    s += _degradado("i@", de_lado, ((0, m["sombra"]), (.3, m["medio"]), (.5, m["claro"]), (.7, m["medio"]), (1, m["sombra"])))
    s += (f'<radialGradient id="e@" cy=".3" r=".8"><stop offset="0" stop-color="{claro_esmalte}"/>'
          f'<stop offset="1" stop-color="{hondo_esmalte}"/></radialGradient>'
          '<clipPath id="h@"><ellipse cx="120" cy="150" rx="63" ry="66"/></clipPath>'
          f'<clipPath id="p@"><path d="{dentro}"/></clipPath></defs>')
    # El aro: el frente, el hueco y el piso de adentro que alcanza a verse.
    s += f'<ellipse cx="120" cy="152" rx="86" ry="90" fill="url(#b@)" stroke="{m["sombra"]}" stroke-width="1.2"/>'
    s += f'<path d="M37 167A86 90 0 0 0 203 167" fill="none" stroke="{m["filo"]}" stroke-width="1.4" opacity=".55"/>'
    s += '<g clip-path="url(#h@)"><ellipse cx="120" cy="150" rx="63" ry="66" fill="url(#i@)"/><ellipse cx="120" cy="138" rx="64" ry="66" fill="#050806"/></g>'
    s += f'<ellipse cx="120" cy="150" rx="63" ry="66" fill="none" stroke="{m["sombra"]}" stroke-width="1.2"/>'
    for lado in (-1, 1):
        for grados in (38, 47.5, 57, 66.5):
            t = math.radians(grados)
            s += (f'<use href="#g@" transform="translate({_n(120 + lado * 75 * math.cos(t))} '
                  f'{_n(152 + 78.5 * math.sin(t))}) scale(.6)"/>')
    # La corona: el canto, el bisel, el canal de las piedras, el bisel de adentro y el esmalte.
    corona = _cojin(cx, cy, 93, 75)
    s += f'<path d="{corona}" transform="translate(0 11)" fill="url(#b@)" stroke="{m["sombra"]}" stroke-width="1.2"/>'
    s += f'<path d="{corona}" transform="translate(0 4)" fill="{m["sombra"]}" opacity=".55"/><path d="{corona}" fill="url(#a@)"/>'
    s += f'<path d="{_cojin(cx, cy, 91.6, 73.6)}" fill="none" stroke="{m["filo"]}" stroke-width="1.3" opacity=".85"/>'
    s += f'<path d="{_cojin(cx, cy, 87, 69)}" fill="{m["sombra"]}"/>'
    for i, (x, y) in enumerate(_alrededor(cx, cy, 77.6, 60, 32)):
        s += f'<use href="#g@" transform="translate({_n(x)} {_n(y)}) rotate({i * 47 % 45})"/>'
    s += f'<path d="{_cojin(cx, cy, 68.6, 51.4)}" fill="url(#a@)"/><path d="{dentro}" fill="url(#e@)" stroke="{m["sombra"]}" stroke-width="1.4"/>'
    yardas = "".join(f"M{cx + k * 13} 40V160" for k in range(-5, 6))
    s += (f'<g clip-path="url(#p@)"><path d="{yardas}" stroke="#fff" stroke-opacity=".09"/>'
          '<path d="M30 30H118L66 160H20Z" fill="#fff" opacity=".07"/></g>')
    # La A de la casa y los letreros, con su sombra abajo.
    a, linea = marca.ruta_a(), marca.ruta_linea()
    s += f'<path d="{a}{linea}" transform="translate(94.4 72.8) scale(.8)" opacity=".5"/>'
    s += (f'<g transform="translate(94.4 71.2) scale(.8)"><path d="{a}" fill="{m["luz"]}"/>'
          f'<path d="{linea}" fill="{marca.ORO if metal == "oro" else m["claro"]}"/></g>')
    letras = (_en_arco(letrero, cx, cy + 92, 124, 10.5, arriba=True)
              + _en_arco(str(anio), cx, cy - 92, 133, 10.5, arriba=False))
    s += (f'<path id="t@" d="{letras}" transform="translate(0 1.1)" fill-rule="evenodd" opacity=".5"/>'
          f'<path d="{letras}" fill="{m["luz"]}" fill-rule="evenodd"/>')
    return _dibujo(s + _destello(46, 48, 15) + _destello(188, 139, 10, 0.85) + _destello(171, 41, 7, 0.8))


# --- los de los demás --------------------------------------------------------


def _aro(tonos: tuple[str, ...], rx: int, ry: int, cy: int, grueso: int) -> str:
    """Un aro delgado visto de frente: el canto de adentro y el metal."""
    luz, claro, medio, hondo, sombra = tonos
    cx = 120
    def anillo(x, y, a, b, sentido):
        return f"M{x} {y}a{a} {b} 0 1 {sentido} {2 * a} 0a{a} {b} 0 1 {sentido} {-2 * a} 0Z"
    afuera = anillo(cx - rx, cy, rx, ry, 0)
    a, b = rx - grueso, ry - grueso
    return (
        "<defs>"
        + _degradado("r@", 'x1="0" x2="1" y1="0" y2=".5"', ((0, hondo), (.16, claro), (.28, luz), (.46, medio), (.7, hondo), (.86, claro), (1, hondo)))
        + _degradado("q@", 'x1="0" x2="0" y1="0" y2="1"', ((0, sombra), (.7, hondo), (1, medio))) + "</defs>"
        + f'<path fill-rule="evenodd" d="{afuera}{anillo(cx - a + 5, cy - 7, a - 5, b - 3, 1)}" fill="url(#q@)"/>'
        + f'<path fill-rule="evenodd" d="{afuera}{anillo(cx - a, cy, a, b, 1)}" fill="url(#r@)" stroke="{sombra}" stroke-width="1.2"/>'
    )


def _de_fantasia() -> str:
    """Chapa de oro con un vidriote verde. Donde se peló, se ve verde."""
    s = _aro(("#fff7cf", "#f3cf62", "#cf9a26", "#7d5410", "#3a2503"), 78, 82, 150, 15)
    for x, y, r, giro in ((66, 200, 13, 38), (98, 222, 9, 14), (176, 193, 11, -42)):
        s += (f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="4.6" transform="rotate({giro} {x} {y})" fill="#5f8f78"/>'
              f'<ellipse cx="{x - 1}" cy="{y - 1}" rx="{_n(r * .6)}" ry="2.2" transform="rotate({giro} {x} {y})" fill="#8fc4a8"/>')
    fuera = [(74, 34), (96, 14), (144, 14), (166, 34), (166, 84), (144, 104), (96, 104), (74, 84)]
    mesa = [(92, 42), (102, 32), (138, 32), (148, 42), (148, 76), (138, 86), (102, 86), (92, 76)]
    montura = _poligono([(x + (x - 120) * .09, y + (y - 59) * .1) for x, y in fuera])
    s += ('<path d="M84 96L96 122H144L156 96Z" fill="#7d5410" stroke="#3a2503"/>'
          f'<path d="{montura}" fill="url(#r@)" stroke="#3a2503" stroke-width="1.2"/>')
    for i, color in enumerate(("#8ff5c4", "#3fd495", "#1fa86f", "#0d7a4d", "#0a5f3b", "#12935e", "#2cc083", "#c9ffe4")):
        j = (i + 1) % 8
        s += f'<path d="{_poligono((fuera[i], fuera[j], mesa[j], mesa[i]))}" fill="{color}"/>'
    s += (f'<path d="{_poligono(mesa)}" fill="#26b87b"/><path d="M92 76L138 32H102L92 42Z" fill="#d6ffea" opacity=".6"/>'
          '<path d="M110 86L148 50V62L124 86Z" fill="#fff" opacity=".28"/>')
    for x, y in ((80, 24), (160, 24), (80, 94), (160, 94)):
        s += (f'<circle cx="{x}" cy="{y}" r="6.5" fill="#e6b53c" stroke="#5a3c08"/>'
              f'<circle cx="{x - 2}" cy="{y - 2}" r="2.2" fill="#fff6cc"/>')
    return _dibujo(s + _destello(98, 34, 13))


def _de_maquinita() -> str:
    """De plástico y talla única, con una estrella y su balón."""
    aro = "M106 229A79 82 0 1 1 134 229"
    s = "<defs>" + _degradado("k@", 'x1="0" x2="1"', ((0, "#b8156f"), (.22, "#ff77bd"), (.34, "#ffd0e8"), (.5, "#f63fa0"), (.8, "#b8156f"), (1, "#f268b3")))
    s += ('<radialGradient id="l@" cx=".34" cy=".26" r=".9"><stop offset="0" stop-color="#fff6b0"/><stop offset=".3" stop-color="#ffd92e"/>'
          '<stop offset=".75" stop-color="#f0a900"/><stop offset="1" stop-color="#b87400"/></radialGradient>'
          '<radialGradient id="m@" cx=".34" cy=".24" r=".95"><stop offset="0" stop-color="#e9a06a"/><stop offset=".45" stop-color="#b05a24"/>'
          '<stop offset="1" stop-color="#6b2f0d"/></radialGradient></defs>')
    s += (f'<g fill="none" stroke-linecap="round"><path d="{aro}" stroke="#6d0b41" stroke-width="22"/>'
          f'<path d="{aro}" stroke="url(#k@)" stroke-width="18.5"/><path d="M52 186A76 79 0 0 1 60 98" stroke="#fff" stroke-width="4" opacity=".7"/></g>')
    estrella = []
    for i in range(10):
        largo, angulo = 62 if i % 2 == 0 else 42, -math.pi / 2 + math.pi / 5 * i
        estrella.append((120 + largo * math.cos(angulo), 72 + largo * math.sin(angulo)))
    forma, balon = _poligono(estrella), "M80 72C92 46 148 46 160 72C148 98 92 98 80 72Z"
    s += (f'<g stroke-linejoin="round"><path d="{forma}" fill="#8a5600" stroke="#8a5600" stroke-width="13" transform="translate(0 5)"/>'
          f'<path d="{forma}" fill="url(#l@)" stroke="url(#l@)" stroke-width="11"/></g>')
    s += (f'<g transform="rotate(-24 120 72)"><path d="{balon}" fill="#3c1804" transform="translate(1 3)"/><path d="{balon}" fill="url(#m@)"/>'
          '<g fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round"><path d="M92 58.5C97 67 97 77 92 85.5M148 58.5C143 67 143 77 148 85.5" stroke-width="4" stroke-linecap="butt"/>'
          '<path d="M106 72H134M110 66V78M116.5 66V78M123.5 66V78M130 66V78"/></g></g>')
    return _dibujo(s + '<path d="M101 43Q109 37 114 26" stroke="#fff" stroke-width="4" stroke-linecap="round" fill="none" opacity=".75"/>')


def _de_dulce() -> str:
    """El caramelo en su base de plástico, ya con una mordida."""
    s = _aro(("#fff", "#c9f1ff", "#54bfe8", "#1b7fae", "#0a3d59"), 74, 76, 158, 17)
    s += "<defs>" + _degradado("d@", 'x1="0" x2="1" y1="0" y2="1"', ((0, "#ffb3c4"), (.4, "#ff3f68"), (1, "#b3052f"))) + "</defs>"
    s += ('<path d="M62 92Q120 124 178 92L166 114Q120 136 74 114Z" fill="#1b7fae" stroke="#0a3d59" stroke-width="1.2"/>'
          '<path d="M62 92Q120 124 178 92L175 98Q120 129 65 98Z" fill="#c9f1ff"/>')
    fuera = [(58, 60), (86, 24), (154, 24), (182, 60), (164, 98), (120, 114), (76, 98)]
    mesa = [(90, 58), (102, 40), (138, 40), (150, 58), (142, 80), (120, 90), (98, 80)]
    for i, color in enumerate(("#ff8fa8", "#ff6485", "#e01c49", "#b90a35", "#a3032c", "#cc1540", "#ff4f74")):
        j = (i + 1) % 7
        s += f'<path d="{_poligono((fuera[i], fuera[j], mesa[j], mesa[i]))}" fill="{color}"/>'
    s += (f'<path d="{_poligono(mesa)}" fill="url(#d@)"/><path d="{_poligono(fuera)}" fill="none" stroke="#7a0322" stroke-width="1.6" stroke-linejoin="round"/>'
          '<path d="M95 56L105 43H124L103 74Z" fill="#fff" opacity=".62"/><path d="M68 58L86 34" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity=".7"/>'
          '<path d="M182 60L164 98L150 103Q147 91 156 86Q150 76 161 71Q160 60 172 57Q177 52 178.5 55.3Z" fill="#7a0322"/>'
          '<path d="M150 103Q147 91 156 86Q150 76 161 71Q160 60 172 57" fill="none" stroke="#ffc2cf" stroke-width="2.4" stroke-linecap="round"/>')
    return _dibujo(s + _destello(86, 30, 11, 0.9))


def _de_refresco() -> str:
    """La anilla de la lata."""
    fuera = "M120 14C164 14 182 42 180 84C178.5 112 172 122 172 150C172 210 158 240 120 240C82 240 68 210 68 150C68 122 61.5 112 60 84C58 42 76 14 120 14Z"
    dedo = "M120 128C146 128 152 140 152 166C152 202 142 220 120 220C98 220 88 202 88 166C88 140 94 128 120 128Z"
    s = "<defs>" + _degradado("n@", 'x1="0" x2="1" y1="0" y2="1"', ((0, "#fff"), (.2, "#cfd8df"), (.45, "#8b98a3"), (.6, "#eef3f6"), (.8, "#a3b0ba"), (1, "#5d6a75"))) + "</defs>"
    s += (f'<g transform="rotate(-16 120 128)"><path fill-rule="evenodd" d="{fuera}{dedo}" fill="#2b343b" transform="translate(3 6)"/>'
          f'<path fill-rule="evenodd" d="{fuera}{dedo}" fill="url(#n@)" stroke="#3b464f" stroke-width="1.4"/>'
          '<g fill="none" stroke="#fff" stroke-width="2.5"><path d="M120 22C158 22 174 46 172 84C170.5 110 164 122 164 150C164 204 152 232 120 232C88 232 76 204 76 150C76 122 69.5 110 68 84C66 46 82 22 120 22Z" opacity=".7"/>'
          f'<path d="{dedo}" opacity=".55" transform="translate(-1.5 -1.5)"/></g>'
          '<path d="M84 62C84 42 98 34 120 34S156 42 156 62C156 82 148 96 120 96S84 82 84 62Z" fill="#a7b3bd" stroke="#5d6a75" stroke-width="1.6"/>'
          '<path d="M88 60C89 45 101 38.5 120 38.5S151 45 152 60" fill="none" stroke="#fff" stroke-width="2.6" opacity=".8"/>'
          '<circle cx="120" cy="66" r="17" fill="#7c8994" stroke="#4a555f" stroke-width="1.4"/><circle cx="118" cy="64" r="13.5" fill="#c6d0d7"/>'
          '<path d="M110 60A10 10 0 0 1 122 55" stroke="#fff" stroke-width="3" stroke-linecap="round" fill="none"/></g>')
    return _dibujo(s + _destello(76, 44, 13, 0.9))


def _alambrito() -> str:
    """El del pan de caja, con su torzal y las puntas cada una para su lado."""
    def tira(d: str, ancho: int = 17) -> str:
        return (f'<path d="{d}" stroke="#5e4c17" stroke-width="{_n(ancho + 2.6)}"/><path d="{d}" stroke="url(#o@)" stroke-width="{ancho}"/>'
                f'<path d="{d}" stroke="#a48a3a" stroke-width="2.2" opacity=".85"/>')
    s = "<defs>" + _degradado("o@", 'x1="0" x2="1" y1="0" y2="1"', ((0, "#fffef2"), (.5, "#f1e6b8"), (1, "#cdb56a"))) + '</defs><g fill="none" stroke-linejoin="round">'
    s += tira("M112 92C62 98 40 134 45 170C50 212 84 238 122 236C164 234 196 204 195 164C194 126 170 98 128 92")
    s += tira("M104 98C110 84 132 82 134 68", 15) + tira("M137 98C132 84 108 82 106 68", 15)
    s += tira("M106 70C108 56 130 54 133 42", 14) + tira("M134 70C132 56 110 54 107 42", 14)
    s += tira("M107 44C100 28 84 22 62 24", 15) + tira("M133 44C142 24 158 14 182 18", 15)
    return _dibujo(s + "</g>")


def anillos(anio: int, definitivos: bool = True) -> dict[str, str]:
    """Los ocho dibujos, por nivel. Los tres de quien cobra llevan grabado el año.

    Mientras la temporada no cierre (`definitivos` en falso) dicen «HASTA AHORA» y no «CAMPEÓN».
    """
    dibujos = {
        metal: _de_campeon(metal, anio, _LETREROS[metal] if definitivos else _POR_AHORA)
        for metal in ("oro", "plata", "bronce")
    }
    dibujos.update(fantasia=_de_fantasia(), maquinita=_de_maquinita(), dulce=_de_dulce(),
                   refresco=_de_refresco(), alambrito=_alambrito())
    return {nivel: dibujos[nivel] for nivel in NIVELES}
