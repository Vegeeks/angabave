"""La recta final: el portal al atardecer desde el 26 de diciembre, el tablero de focos y la carrera.

Lo más importante de aquí: mientras falten partidos, nada le dice «campeón» a nadie.
"""

import json
import os
import re
import shutil
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import pytest

from quiniela.anillos import anillos
from quiniela.espn import ZONA_CDMX, Partido
from quiniela.render_html import (
    BASE_OCASO,
    CONTRASTE_MINIMO,
    SemanaRender,
    contraste,
    es_recta_final,
    generar_html,
    tema_ocaso,
    temas_equipos,
)
from quiniela.scoring import tabla_semana

RAIZ = Path(__file__).resolve().parent.parent
PLANTILLAS = RAIZ / "quiniela" / "plantillas"
con_node = pytest.mark.skipif(shutil.which("node") is None, reason="hace falta node")

GENTE = ["Ana", "Beto Alvarez", "Cris", "Dani", "Eva", "Fer", "Gabriel Barrera", "Hugo", "Iris", "Juan Santoyo"]
AHORA = datetime(2026, 12, 28, 16, 0, tzinfo=ZONA_CDMX)


def _temporada(hasta: int, *, abiertos: int = 0, faltantes: int = 0, siguiente: bool = True) -> tuple[list[SemanaRender], pd.DataFrame]:
    """Semanas 1 a `hasta` con cuatro partidos; la última con `abiertos` sin jugar y `faltantes` sin repartir."""
    semanas, aciertos = [], {nombre: {} for nombre in GENTE}
    for n in range(1, hasta + 1):
        dia = datetime(2026, 9, 13, 17, 0, tzinfo=timezone.utc) + timedelta(days=7 * (n - 1))
        juegos = [("Lions", "Bills"), ("Jets", "Bears"), ("Rams", "Chiefs"), ("Ravens", "Browns")]
        partidos = []
        for i, (v, l) in enumerate(juegos):
            listo = n < hasta or i < len(juegos) - abiertos
            partidos.append(Partido(v, l, 17, 24, l, True, "Final", dia + timedelta(hours=i)) if listo
                            else Partido(v, l, 0, 0, None, False, "Scheduled", dia + timedelta(hours=i)))
        # Cada quien falla distinto y siempre igual: la tabla sale con empates y con un último lugar claro.
        picks = {nombre: [v if (k * 3 + n * 5 + i * 7) % 10 < k else l for i, (v, l) in enumerate(juegos)] for k, nombre in enumerate(GENTE)}
        tabla = tabla_semana(partidos, picks, partidos)
        for fila in tabla.to_dict("records"):
            aciertos[fila["participante"]][f"S{n}"] = int(fila["firme"])
        esperan = [Partido("Texans", "Colts", inicio=dia + timedelta(days=1, hours=i)) for i in range(faltantes)] if n == hasta else []
        semanas.append(SemanaRender(n, partidos, picks, tabla, faltantes=esperan))
    if siguiente and hasta < 18:
        dia = datetime(2026, 9, 13, 17, 0, tzinfo=timezone.utc) + timedelta(days=7 * hasta)
        semanas.append(SemanaRender(hasta + 1, [Partido("Bears", "Vikings", 0, 0, None, False, "Scheduled", dia)]))
    jugados = sum(s.cerrados for s in semanas if s.picks)
    filas = [{"participante": nombre, "acumulado": sum(suyos.values()), "errores": jugados - sum(suyos.values()),
              "porcentaje": sum(suyos.values()) / jugados, **suyos} for nombre, suyos in aciertos.items()]
    general = pd.DataFrame(filas).sort_values(["acumulado", "participante"], ascending=[False, True], kind="stable")
    general.insert(0, "posicion", [1 + int((general["acumulado"] > t).sum()) for t in general["acumulado"]])
    return semanas, general.reset_index(drop=True)


def _pagina(tmp_path: Path, momento: datetime = AHORA, **opciones) -> str:
    semanas, general = _temporada(**opciones)
    return generar_html(anio=2026, semanas=semanas, tabla_acumulada=general, ruta_salida=tmp_path / "index.html",
                        momento=momento).read_text(encoding="utf-8")


def _datos(html: str) -> dict:
    return json.loads(re.search(r'<script type="application/json" id="datos">(.*?)</script>', html, re.S).group(1).replace("\\u003c", "<"))


def _guion(html: str) -> str:
    """El guion principal, ya armado: es el que corre en los teléfonos."""
    return max(re.findall(r"<script>(.*?)</script>", html, re.S), key=len)


def _funcion(texto: str, nombre: str) -> str:
    inicio = re.search(rf"\n  (async )?function {nombre}\(", texto).start() + 1
    return texto[inicio:texto.index("\n  }\n", inicio) + 5]


def _constante(texto: str, nombre: str, fin: str = ";\n") -> str:
    inicio = texto.index(f"  const {nombre} = ")
    return texto[inicio:texto.index(fin, inicio) + len(fin)]


def _node(codigo: str):
    # Por la entrada y no como argumento: en Linux un argumento no pasa de 128 KB y aquí van los datos de la página.
    r = subprocess.run(["node", "-"], input=codigo, capture_output=True, text=True, encoding="utf-8",
                       env={**os.environ, "TZ": "America/Mexico_City"})
    assert r.returncode == 0, r.stderr[-2000:]
    return json.loads(r.stdout)


# --- cuándo entra ------------------------------------------------------------------


@pytest.mark.parametrize("hasta, momento, esperado", [
    (16, datetime(2026, 12, 26, 5, 59, tzinfo=ZONA_CDMX), False),   # todavía es navidad
    (16, datetime(2026, 12, 26, 6, 0, tzinfo=ZONA_CDMX), True),
    (18, datetime(2027, 1, 12, 9, 0, tzinfo=ZONA_CDMX), True),      # la temporada ya cerró y sigue
    (15, datetime(2026, 12, 28, 9, 0, tzinfo=ZONA_CDMX), False),    # sin la 16 en la mesa, no
    (3, datetime(2027, 9, 28, 9, 0, tzinfo=ZONA_CDMX), False),      # otra temporada: arranca de cero
])
def test_cuando_entra_la_recta_final(hasta, momento, esperado):
    assert es_recta_final(_temporada(hasta)[0], 2026, momento) is esperado


def test_la_pagina_se_quita_la_navidad_y_se_pone_el_atardecer(tmp_path: Path):
    antes = _pagina(tmp_path / "a", momento=datetime(2026, 12, 25, 9, 0, tzinfo=ZONA_CDMX), hasta=16, abiertos=1)
    ahora = _pagina(tmp_path / "b", hasta=16, abiertos=1)
    navidad = ('data-fiesta="navidad"', "function lucesDeNavidad", "function regalosDeLaGeneral", "ARBOL", "PAVO", "copo-cae")
    assert all(cosa in antes for cosa in navidad) and '<div class="cielo">' not in antes
    assert not any(cosa in ahora for cosa in navidad)
    assert '<div class="cielo">' in ahora and "function prenderTablero" in ahora
    datos = _datos(ahora)
    assert [f["clave"] for f in datos["fiestas"]] == ["recta-final"] and datos["fiestas"][0]["semanas"] == [17, 18]
    assert datos["focos"] == {} and datos["fondo"] == BASE_OCASO["bg"].lower()


@con_node
@pytest.mark.parametrize("opciones", [
    {"hasta": 16, "abiertos": 1}, {"hasta": 18, "abiertos": 0}, {"hasta": 18, "faltantes": 2}, {"hasta": 5}, {"hasta": 2},
])
def test_los_guiones_compilan_en_cualquier_momento(tmp_path: Path, opciones):
    html = _pagina(tmp_path, **opciones)
    for i, guion in enumerate(re.findall(r"<script>(.*?)</script>", html, re.S)):
        ruta = tmp_path / f"g{i}.js"
        ruta.write_text(guion, encoding="utf-8")
        r = subprocess.run(["node", "--check", str(ruta)], capture_output=True, text=True)
        assert r.returncode == 0, r.stderr[:600]


# --- nadie es campeón antes de tiempo ------------------------------------------------


@pytest.mark.parametrize("opciones, cerrada", [
    ({"hasta": 16, "abiertos": 1}, False),
    ({"hasta": 17}, False),
    ({"hasta": 18, "abiertos": 1}, False),
    # El sábado de la 18: se acabaron los que ya repartió el organizador, pero faltan los del domingo.
    ({"hasta": 18, "faltantes": 14}, False),
    ({"hasta": 18}, True),
])
def test_el_titulo_definitivo_espera_al_ultimo_partido(tmp_path: Path, opciones, cerrada):
    html = _pagina(tmp_path, momento=datetime(2027, 1, 10, 23, 0, tzinfo=ZONA_CDMX), **opciones)
    datos = _datos(html)
    assert datos["premios"]["temporada_cerrada"] is cerrada
    # Las letras van dibujadas: se compara el juego entero, el de «HASTA AHORA» contra el de «CAMPEÓN».
    grabados = json.loads(re.search(r'id="datos-anillos">(.*?)</script>', html, re.S).group(1))
    assert grabados == anillos(2026, definitivos=cerrada)
    assert anillos(2026, True)["oro"] != anillos(2026, False)["oro"]


def test_todo_lo_que_dice_campeon_pregunta_primero_si_ya_acabo():
    """Cada «campeón» a secas del guion va detrás de definitiva(): si no, se da un título con partidos por jugarse."""
    texto = (PLANTILLAS / "temporada.js.j2").read_text(encoding="utf-8")
    # La lista de anillos dice de quién es cada uno; quien la pinta le agrega «, hasta ahora».
    lista = _constante("\n" + texto, "NIVELES", "]];\n")
    assert 'depremio && !definitiva() ? chiste + ", hasta ahora" : chiste' in texto
    for guion in (texto.replace(lista, ""), (PLANTILLAS / "ocaso.js.j2").read_text(encoding="utf-8")):
        for renglon in guion.splitlines():
            if renglon.strip().startswith(("//", "/*", "*")):
                continue
            for hallado in re.finditer(r"[Cc]ampe(ón|ones)", renglon):
                despues = renglon[hallado.end():hallado.end() + 14]
                assert "definitiva()" in renglon or "hasta ahora" in despues, renglon.strip()[:160]
    assert 'definitiva() ? "Campeones" : "Campeones hasta ahora"' in texto
    assert "const definitiva = () => D.premios.temporada_cerrada === true;" in texto


# --- los colores -------------------------------------------------------------------


def test_el_atardecer_se_lee_en_todos_los_temas():
    temas = {"sin equipo": tema_ocaso(), **{f"{e} {d}": t for e, ts in temas_equipos(True).items() for d, t in ts.items()}}
    assert len(temas) == 65
    for nombre, tema in temas.items():
        for fondo in ("--bg", "--panel", "--panel2"):
            assert contraste(tema["--txt"], tema[fondo]) >= 7, (nombre, fondo)
            assert contraste(tema["--tenue"], tema[fondo]) >= CONTRASTE_MINIMO, (nombre, fondo)
            assert contraste(tema["--acento"], tema[fondo]) >= CONTRASTE_MINIMO, (nombre, fondo)


def test_el_oro_y_la_pastilla_del_atardecer_se_leen():
    css = (PLANTILLAS / "ocaso.css.j2").read_text(encoding="utf-8")
    valor = lambda v: re.search(rf"--{v}:(#[0-9A-Fa-f]{{6}})", css).group(1)
    assert contraste(valor("oro"), BASE_OCASO["bg"]) >= 7
    assert contraste(valor("pastilla-txt"), valor("pastilla")) >= 7


# --- el sol y el tablero -----------------------------------------------------------


@con_node
def test_el_sol_baja_con_cada_partido():
    texto = "\n" + (PLANTILLAS / "ocaso.js.j2").read_text(encoding="utf-8")
    alturas = _node(_constante(texto, "alturaDelSol") + "console.log(JSON.stringify([60, 48, 33, 16, 1, 0].map(alturaDelSol)));")
    assert alturas[:2] == [1, 1] and alturas[-1] == 0
    assert all(a > b for a, b in zip(alturas[1:], alturas[2:]))


def _tablero(html: str, cuerpo: str):
    """Corre el tablero con los datos de esa página y sin navegador."""
    guion = _guion(html)
    piezas = [_constante(guion, "FOCOS_LETRA"), "let letrasDeFocos = null;", _constante(guion, "TILDES_FOCOS"), _constante(guion, "ALTO_TABLERO"),
              _constante(guion, "definitiva"), _constante(guion, "ordinal")]
    piezas += [_funcion(guion, f) for f in ("letraDeFocos", "renglonDeFocos", "mensajeEnFocos", "semanasPorEmpezar", "partidosQueFaltan", "mensajesDelTablero", "dineroCobrado")]
    return _node(f"""const D = {json.dumps(_datos(html))}, TEMPORADA = D.temporada;
    const todosLosJuegos = (s) => s.partidos.concat(s.por_entregar || []);
    {chr(10).join(piezas)}
    {cuerpo}""")


@con_node
def test_cada_letra_del_tablero_tiene_sus_siete_renglones():
    texto = "\n" + (PLANTILLAS / "ocaso.js.j2").read_text(encoding="utf-8")
    letras = _node(_constante(texto, "FOCOS_LETRA") + "console.log(JSON.stringify(FOCOS_LETRA));")
    assert len(letras) % 8 == 0
    tabla = {letras[i]: letras[i + 1:i + 8] for i in range(0, len(letras), 8)}
    assert len(tabla) == len(letras) // 8          # ninguna repetida
    assert all(re.fullmatch(r"[0-9a-v]{7}", filas) for filas in tabla.values())
    assert set("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789$%.,-:º") <= set(tabla)


@con_node
@pytest.mark.parametrize("opciones", [{"hasta": 16, "abiertos": 1}, {"hasta": 17}, {"hasta": 17, "abiertos": 2}, {"hasta": 18, "abiertos": 2}, {"hasta": 18}])
def test_todos_los_mensajes_caben_en_el_tablero_del_telefono(tmp_path: Path, opciones):
    html = _pagina(tmp_path, **opciones)
    salida = _tablero(html, f"""
      const todos = [null, ...D.participantes.keys()].flatMap((i) => mensajesDelTablero(i));
      console.log(JSON.stringify(todos.map((m) => [m, mensajeEnFocos(m, 80) !== null])));""")
    assert len(salida) > 40
    assert not [m for m, cabe in salida if not cabe]


@con_node
def test_el_tablero_dice_bien_lo_que_falta(tmp_path: Path):
    def primeros(carpeta, **opciones):
        return _tablero(_pagina(tmp_path / carpeta, **opciones), "console.log(JSON.stringify(mensajesDelTablero(0).slice(0, 3).map((m) => m.join(' '))));")
    # Con cuatro partidos por semana, 272 menos los jugados.
    a_medias = primeros("a", hasta=16, abiertos=1)
    assert a_medias[0] == f"QUEDAN {272 - 63} PARTIDOS" and a_medias[1] == "FALTAN LA 17 Y LA 18" and a_medias[2].startswith("VAS ")
    assert primeros("b", hasta=17)[1] == "SOLO FALTA LA 18"
    # Con la 17 a medias no se puede decir que solo falta la 18.
    assert primeros("c", hasta=17, abiertos=2)[1] == "VA LA 17 Y FALTA LA 18"
    assert primeros("d", hasta=18, abiertos=2)[1] == "ÚLTIMA SEMANA"


@con_node
def test_el_tablero_no_da_por_cerrado_lo_que_no_es_oficial(tmp_path: Path):
    """Con el último silbatazo ESPN ya dice «final», pero el conteo tarda unos minutos: todavía es «vas»."""
    a_punto = _pagina(tmp_path / "a", hasta=18, abiertos=1)
    dice = _tablero(a_punto, """
      D.semanas.forEach((s) => s.partidos.forEach((p) => { if (!p.cerrado) p.porConfirmar = true; }));
      console.log(JSON.stringify(mensajesDelTablero(0).map((m) => m.join(" "))));""")
    assert any(m.startswith("VAS ") for m in dice) and not any(m.startswith(("QUEDASTE", "GANASTE")) for m in dice)
    cerrada = _pagina(tmp_path / "b", hasta=18)
    total = _datos(cerrada)["temporada"]["gente"][0]["suma"]
    dice = _tablero(cerrada, "console.log(JSON.stringify(mensajesDelTablero(0).map((m) => m.join(' '))));")
    assert any(m.startswith("QUEDASTE ") for m in dice) and dice[-1] == f"GANASTE {total}"


@con_node
@pytest.mark.parametrize("jugadas", [16, 17, 18])
@pytest.mark.parametrize("ancho", [288, 343, 358])
def test_en_la_grafica_de_lugares_nada_se_sale_ni_se_encima(jugadas, ancho):
    texto = "\n" + (PLANTILLAS / "temporada.js.j2").read_text(encoding="utf-8")
    casos = [[3] * jugadas, [1, 8, 5] + [2] * (jugadas - 3), list(range(20, 20 + jugadas)), [34] * jugadas, [1] * jugadas]
    salida = _node("const ordinal = (n) => n + '.º';" + _funcion(texto, "acomodoDeLugares") + f"""
      console.log(JSON.stringify({json.dumps(casos)}.map((lug) => {{
        const a = acomodoDeLugares({{ lug, ganadas: [] }}, lug.map((_, k) => k + 1), 18, {ancho}, 196);
        return {{ puntos: a.puntos, letras: a.letras, piso: a.piso }};
      }})));""")
    for a in salida:
        assert all(14 <= p["x"] <= ancho - 14 and 20 <= p["y"] <= 170 for p in a["puntos"])
        cajas = []
        for letra in a["letras"]:
            largo = 8 * len(letra["t"])
            x0 = letra["x"] - (largo / 2 if letra["ancla"] == "middle" else 0)
            assert x0 >= 0 and x0 + largo <= ancho, letra
            cajas.append((x0, x0 + largo, letra["y"] - 11, letra["y"] + 3))
        for i, c in enumerate(cajas):
            assert not any(c[0] < d[1] and d[0] < c[1] and c[2] < d[3] and d[2] < c[3] for d in cajas[i + 1:]), a["letras"]


@con_node
def test_el_liston_de_la_recta_final():
    texto = "\n" + (PLANTILLAS / "ocaso.js.j2").read_text(encoding="utf-8")
    momentos = [int(datetime(*d, tzinfo=ZONA_CDMX).timestamp() * 1000) for d in
                ((2026, 12, 28, 12), (2026, 12, 31, 20), (2027, 1, 1, 10), (2027, 1, 5, 10))]
    salida = _node(_funcion(texto, "textoDeRectaFinal") + f"""
      const m = {json.dumps(momentos)};
      console.log(JSON.stringify([m.map((t) => textoDeRectaFinal(33, t)), textoDeRectaFinal(0, m[3])]));""")
    assert salida == [["Recta final", "Feliz Año Nuevo", "Feliz Año Nuevo", "Recta final"], "Se acabó la temporada"]


# --- la carrera --------------------------------------------------------------------


def _carrera(cuerpo: str):
    # Lo que cambia con la recta final son colores: el acomodo es el mismo.
    texto = "\n" + (PLANTILLAS / "temporada.js.j2").read_text(encoding="utf-8")
    return _node("\n".join(_funcion(texto, f) for f in ("acomodoDeCarrera", "quienEnLaCarrera")) + f"""
      const semanas = Array.from({{ length: 16 }}, (_, k) => k + 1);
      const gente = Array.from({{ length: 34 }}, (_, i) => {{
        const sem = {{}}; let total = 0;
        semanas.forEach((n) => {{ sem[n] = 6 + ((i * 7 + n * 5) % 8) + (i < 8 ? 1 : 0); total += sem[n]; }});
        return {{ i, sem, total }};
      }}).sort((a, b) => b.total - a.total).map((g, i) => ({{ ...g, cobra: i < 3 }}));
      {cuerpo}""")


@con_node
@pytest.mark.parametrize("ancho, nombre", [(288, 78), (328, 84), (358, 84), (398, 90), (860, 160)])
def test_en_la_carrera_no_se_encima_ningun_nombre(ancho, nombre):
    a = _carrera(f"console.log(JSON.stringify(acomodoDeCarrera(gente, semanas, {ancho}, {nombre})));")
    pasos = [b - a_ for a_, b in zip(a["renglones"], a["renglones"][1:])]
    assert len(a["renglones"]) == len(a["hilos"]) == 34      # nadie falta
    assert min(pasos) >= 17                                  # letra de 14 px: cabe con aire
    # Quien cobra queda separado del resto, y la raya con su letrero cae en ese hueco sin tocar a nadie.
    assert pasos[2] == max(pasos) and a["renglones"][2] + 8 < a["corte"] < a["renglones"][3] - 24
    # Los hilos salen y terminan dentro del dibujo, a la izquierda de los nombres.
    assert all(10 <= p["x"] <= a["punta"] - 20 and 0 <= p["y"] <= a["alto"] for hilo in a["hilos"] for p in hilo)
    assert a["cortes"][-1] == 16 and a["nombres"] + nombre == ancho
    # Entre dos semanas rotuladas siempre hay lugar para sus letras.
    assert a["hilos"][0][1]["x"] - a["hilos"][0][0]["x"] >= 14


@con_node
def test_al_tocar_un_nombre_sale_esa_persona():
    salida = _carrera("""
      const a = acomodoDeCarrera(gente, semanas, 358, 84);
      console.log(JSON.stringify({
        nombres: a.renglones.map((y) => quienEnLaCarrera(a, a.nombres + 10, y)),
        hilo: quienEnLaCarrera(a, a.hilos[5][1].x, a.hilos[5][1].y),
        vacio: quienEnLaCarrera(a, a.hilos[0][0].x, a.alto + 400),
      }));""")
    assert [q["i"] for q in salida["nombres"]] == list(range(34)) and all(q["corte"] is None for q in salida["nombres"])
    assert salida["hilo"]["corte"] == 1 and salida["vacio"] is None


def test_tocar_a_alguien_no_repite_la_entrada():
    """Al pasarlo al frente se repetía la entrada y su nombre desaparecía dos segundos."""
    carrera = _funcion("\n" + (PLANTILLAS / "temporada.js.j2").read_text(encoding="utf-8"), "carrera")
    assert carrera.index('caja.classList.remove("espera", "corre");') < carrera.index("uno.parentNode.appendChild(uno);")


# --- la vista de cada quien y su imagen ----------------------------------------------


def test_la_vista_de_la_temporada_esta_conectada(tmp_path: Path):
    html = _pagina(tmp_path, hasta=16, abiertos=1)
    assert 'id="vista-temporada"' in html
    guion = _guion(html)
    # El botón de compartir existe y arma una imagen con la misma salida que las demás.
    exporta = _funcion(guion, "exportarTemporada")
    assert "entregarImagen(r, blob" in exporta and 'lienzo.toBlob(listo, "image/jpeg", 0.9)' in exporta
    # Y también esa imagen dice que faltan partidos.
    assert '"Hasta ahora · " + loQueFalta()' in exporta and "Si terminara hoy: primera" in exporta


def test_con_pocas_semanas_no_hay_temporada_y_la_pagina_sigue_igual(tmp_path: Path):
    html = _pagina(tmp_path, momento=datetime(2026, 9, 28, 9, 0, tzinfo=ZONA_CDMX), hasta=2)
    assert _datos(html)["temporada"] is None
    assert '<div class="cielo">' not in html


def test_el_campo_termina_en_la_linea_aunque_la_vista_venga_entrando():
    """Medido a media animación, el campo se pasaba 12 px de la línea amarilla."""
    texto = (PLANTILLAS / "index.html.j2").read_text(encoding="utf-8")
    ajusta = _funcion(texto, "ajustarCampo")
    assert "offsetTop" in ajusta and "getBoundingClientRect" not in ajusta
