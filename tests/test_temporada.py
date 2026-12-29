"""«Tu temporada»: las cuentas de cada quien, los reconocimientos y los anillos."""

import re
import xml.etree.ElementTree as ET

import pytest

from quiniela.anillos import anillos
from quiniela.temporada import MINIMO_SEMANAS, PARTIDOS_TEMPORADA, nivel_de, resumen


def _pesos(centavos: int) -> str:
    return f"${centavos / 100:,.2f}".removesuffix(".00")


def _bloque(n: int, picks: list[str], *, ganan: str = "llll", ganadores=(), premio: str = "", abiertos: int = 0) -> dict:
    """Una semana de cuatro partidos. `picks` trae por persona a quién le fue: l local, v visitante."""
    partidos = [{"v": f"V{i}", "l": f"L{i}", "g": g, "t": n * 1000 + i, "cerrado": i < len(ganan) - abiertos} for i, g in enumerate(ganan)]
    return {
        "n": n, "partidos": partidos, "jugadores": list(range(len(picks))),
        "picks": [[1 if letra == "l" else 0 for letra in suyos] for suyos in picks],
        "estado": "en_vivo" if abiertos else "cerrada", "cerrados": len(ganan) - abiertos,
        "oficial": bool(ganadores), "ganadores": list(ganadores), "premio": premio,
    }


def _general(bloques: list[dict]) -> list[dict]:
    """La tabla que saldría de esos bloques, para no escribirla a mano dos veces."""
    gente = range(len(bloques[0]["jugadores"]))
    sem = {p: {str(b["n"]): sum(j["cerrado"] and j["g"] == ("l" if voto else "v") for j, voto in zip(b["partidos"], b["picks"][p]))
               for b in bloques} for p in gente}
    totales = {p: sum(sem[p].values()) for p in gente}
    filas = [{"p": p, "total": totales[p], "sem": sem[p], "pos": 1 + sum(t > totales[p] for t in totales.values())} for p in gente]
    return sorted(filas, key=lambda f: (f["pos"], f["p"]))


# Ana le atina a todo en la 2 y arranca atrás; Beto empieza arriba; Cris y Dani van iguales; Eva siempre al revés.
SEMANAS = [
    _bloque(1, ["lvvv", "llll", "llvv", "llvv", "vvvv"], ganadores=[1], premio="$5,200"),
    _bloque(2, ["llll", "llvv", "lllv", "lllv", "vvvv"], ganadores=[0], premio="$5,200"),
    _bloque(3, ["llll", "lvvv", "llvv", "llvv", "vvvl"], ganadores=[0], premio="$5,200"),
    _bloque(4, ["lllv", "llvv", "llvv", "llvv", "vvvv"], ganadores=[0], premio="$5,200"),
]


def _resumen(bloques=SEMANAS, cobrado=(1560000, 520000, 0, 0, 0), finales=None):
    return resumen(general=_general(bloques), bloques=bloques, cobrado=list(cobrado),
                   finales={0: 1764000, 1: 504000} if finales is None else finales, pesos=_pesos)


def test_con_pocas_semanas_no_hay_historia_que_contar():
    assert MINIMO_SEMANAS == 4
    assert _resumen(SEMANAS[:3]) is None
    # Y una semana a medias no cuenta como cerrada.
    assert _resumen([*SEMANAS[:3], _bloque(4, ["llll"] * 5, abiertos=1)]) is None


def test_los_numeros_de_una_persona():
    t = _resumen()
    ana = t["gente"][0]
    assert (t["jugados"], t["partidos"], t["semanas"]) == (16, PARTIDOS_TEMPORADA, [1, 2, 3, 4])
    assert (ana["pos"], ana["total"], ana["de"], ana["pct"]) == (1, 12, 16, 75)
    # En qué lugar iba al cerrar cada semana: 1, 5, 9 y 12 aciertos contra 4, 6, 7 y 9 de Beto.
    assert ana["lug"] == [4, 2, 1, 1] and ana["lider"] == 2
    assert ana["sem"] == [[1, 1, 4], [2, 4, 4], [3, 4, 4], [4, 3, 4]]
    # A la par de aciertos, su mejor semana es la más reciente.
    assert ana["mejor"] == [3, 4, 4]
    # Los últimos tres de la 1 los falló: la racha va de la 2 a la 4.
    assert ana["racha"] == [11, 2, 4]
    assert ana["ganadas"] == [[2, "$5,200", 1], [3, "$5,200", 1], [4, "$5,200", 1]]
    assert (ana["final"], ana["suma"]) == ("$17,640", "$33,240")


def test_las_sumas_van_en_centavos_y_no_se_pierde_ninguno():
    t = _resumen(cobrado=(381333, 0, 0, 0, 0), finales={0: 252000})
    assert (t["gente"][0]["final"], t["gente"][0]["suma"]) == ("$2,520", "$6,333.33")
    # Quien no ha cobrado ni cobraría no lleva un "$0".
    assert (t["gente"][4]["final"], t["gente"][4]["suma"]) == ("", "")


def test_contra_la_mayoria_gemelos_y_opuestos():
    t = _resumen()
    eva = t["gente"][4]
    assert eva["minoria"][0] == t["atrevido"] == max(g["minoria"][0] for g in t["gente"])
    assert t["gente"][2]["gemelo"] == [3, 100] and t["gente"][3]["gemelo"] == [2, 100]
    assert t["gente"][0]["opuesto"][0] == 4
    # El pick que casi nadie vio: ella sola con el local de la 3.
    ana = t["gente"][0]
    assert ana["raro"] is not None and ana["raro"][2] * 2 < ana["raro"][3]


def test_los_reconocimientos_salen_con_su_cifra():
    honores = {h["t"]: h for h in _resumen()["honores"]}
    assert (honores["La racha más larga"]["p"], honores["La racha más larga"]["v"], honores["La racha más larga"]["x"]) == ([0], "11 seguidos", "semanas 2 a 4")
    # Beto mandó en la 1 y la 2; Ana, en la 3 y la 4: van los dos.
    assert (honores["Más tiempo en la punta"]["p"], honores["Más tiempo en la punta"]["v"]) == ([0, 1], "2 semanas")
    assert honores["Quien más ha cobrado por semana"]["v"] == "$15,600"
    assert honores["Quien más ha cobrado por semana"]["x"] == "ganó 3 semanas"
    assert (honores["Los gemelos"]["p"], honores["Los gemelos"]["v"]) == ([2, 3], "100% iguales")
    # Las dos semanas perfectas más recientes, cada una con su semana.
    perfectas = [h for h in _resumen()["honores"] if h["t"] == "Semana perfecta"]
    assert [(h["x"], h["p"], h["v"]) for h in perfectas] == [("semana 3", [0], "4 de 4"), ("semana 2", [0], "4 de 4")]


def test_una_semana_a_medias_suma_aciertos_pero_no_lidera_ni_es_la_mejor():
    t = _resumen([*SEMANAS, _bloque(5, ["llll", "llll", "llll", "llll", "vvvv"], abiertos=2)])
    ana = t["gente"][0]
    assert ana["sem"][-1] == [5, 2, 2] and ana["de"] == 18
    assert ana["lug"][-1] == 1
    assert ana["mejor"][0] != 5 and ana["lider"] == 2
    assert t["jugados"] == 18


# --- los anillos -------------------------------------------------------------------

NIVELES = {"oro", "plata", "bronce", "fantasia", "maquinita", "dulce", "refresco", "alambrito"}


def test_a_cada_lugar_su_anillo():
    con_34 = [nivel_de(pos, 34) for pos in range(1, 35)]
    assert con_34[:3] == ["oro", "plata", "bronce"]
    assert set(con_34[3:10]) == {"fantasia"} and set(con_34[10:19]) == {"maquinita"} and set(con_34[19:27]) == {"dulce"}
    assert set(con_34[27:33]) == {"refresco"} and con_34[33] == "alambrito"
    # Con empate en el último lugar, todos los de abajo comparten el de pan de caja.
    assert nivel_de(33, 33) == "alambrito"
    # Con tres personas nadie se queda sin su metal.
    assert [nivel_de(p, 3) for p in (1, 2, 3)] == ["oro", "plata", "bronce"]


@pytest.mark.parametrize("definitivos", [True, False])
def test_los_anillos_son_svg_bien_hechos(definitivos):
    juego = anillos(2026, definitivos)
    assert set(juego) == NIVELES
    for nivel, svg in juego.items():
        raiz = ET.fromstring(svg.replace("@", "-1"))
        assert raiz.get("viewBox") == "0 0 240 252", nivel
        # Sirven también como imagen: nada que dependa de la página.
        assert "var(" not in svg and "xmlns" not in svg, nivel
        # Cada copia cambia sus identificadores; si uno no llevara la marca, dos anillos se pisarían.
        assert all(i.endswith("@") for i in re.findall(r'\bid="([^"]+)"', svg)), nivel
        usados = set(re.findall(r"url\(#([^)]+)\)", svg)) | set(re.findall(r'href="#([^"]+)"', svg))
        assert usados <= set(re.findall(r'\bid="([^"]+)"', svg)), nivel


def test_mientras_falten_partidos_ningun_anillo_dice_campeon(monkeypatch):
    por_ahora, final = anillos(2026, False), anillos(2026, True)
    # Los tres de metal llevan el letrero grabado: el provisional y el definitivo no se confunden.
    assert all(por_ahora[n] != final[n] for n in ("oro", "plata", "bronce"))
    # Las letras van dibujadas: se mira qué palabras se mandan grabar.
    grabado = []
    monkeypatch.setattr("quiniela.anillos._de_campeon", lambda metal, anio, letrero: grabado.append(letrero) or "")
    anillos(2026, False)
    assert grabado == ["HASTA AHORA"] * 3
    anillos(2026, True)
    assert grabado[3:] == ["CAMPEÓN", "SUBCAMPEÓN", "TERCERO"]
    # Los de broma no dicen nada, ni antes ni después.
    assert all(por_ahora[n] == final[n] for n in NIVELES - {"oro", "plata", "bronce"})
