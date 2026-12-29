"""La temporada de cada quien: lo que hizo de la semana 1 a hoy.

De aquí salen «Tu temporada», la carrera de la General, los anillos y los reconocimientos.
Son cuentas puras sobre los mismos bloques que se publican: nada de esto toca los aciertos
ni los premios, solo los lee. Los montos se suman en centavos y salen ya escritos.

Todo sirve a media temporada: lo que habla de semanas completas (la mejor, cuántas fuiste
líder) solo mira las que ya cerraron.
"""

from __future__ import annotations

from collections import defaultdict
from typing import Callable

__all__ = ["CORTES", "MINIMO_SEMANAS", "PARTIDOS_TEMPORADA", "nivel_de", "resumen"]

#: Los partidos de una temporada regular: 32 equipos con 17 cada uno.
PARTIDOS_TEMPORADA = 272
#: Con menos semanas que estas no hay historia que contar.
MINIMO_SEMANAS = 4
#: Hasta qué lugar llega cada anillo de los que no cobran. El último lugar es aparte.
CORTES = ((10, "fantasia"), (19, "maquinita"), (27, "dulce"))
#: Desde qué semana cuenta el peor lugar de «El regreso»: antes todos van revueltos.
_DESDE_REGRESO = 3
#: Para «Contra la mayoría» y compañía: cuántos nombres caben en un reconocimiento.
_MAXIMO_EMPATADOS = 4


def nivel_de(pos: int, ultimo: int) -> str:
    """El anillo que le toca a un lugar. `ultimo` es el lugar más bajo de la tabla."""
    if pos <= 3:
        return ("oro", "plata", "bronce")[pos - 1]
    if pos >= ultimo:
        return "alambrito"
    return next((nivel for hasta, nivel in CORTES if pos <= hasta), "refresco")


def _jugadas(bloques: list[dict]) -> tuple[dict[int, list[dict]], dict[int, dict[tuple[int, int], int]]]:
    """Los picks de cada quien en el orden en que se jugaron los partidos ya cerrados.

    Devuelve también lo que eligió en cada partido, para comparar a dos personas.
    """
    filas: dict[int, list[dict]] = defaultdict(list)
    elegidos: dict[int, dict[tuple[int, int], int]] = defaultdict(dict)
    for bloque in bloques:
        partidos = bloque["partidos"]
        for col in sorted(range(len(partidos)), key=lambda c: (partidos[c].get("t") or 9e12, c)):
            juego = partidos[col]
            if not juego.get("cerrado"):
                continue
            votos = [fila[col] for fila in bloque["picks"]]
            for persona, voto in zip(bloque["jugadores"], votos):
                elegidos[persona][bloque["n"], col] = voto
                filas[persona].append({
                    "s": bloque["n"],
                    "eq": juego["l"] if voto == 1 else juego["v"],
                    "ok": juego["g"] == ("l" if voto == 1 else "v"),
                    "con": votos.count(voto),
                    "de": len(votos),
                })
    return filas, elegidos


def _racha(filas: list[dict]) -> list[int]:
    """[cuántos seguidos, semana en que empezó, semana en que acabó] de la más larga."""
    mejor, actual = [], []
    for fila in filas:
        actual = actual + [fila["s"]] if fila["ok"] else []
        if len(actual) > len(mejor):
            mejor = actual
    return [len(mejor), mejor[0], mejor[-1]] if mejor else [0, 0, 0]


def _por_equipo(filas: list[dict]) -> dict[str, list[int]]:
    """Equipo -> [veces que le fuiste y ganó, veces que no]."""
    cuenta: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    for fila in filas:
        cuenta[fila["eq"]][0 if fila["ok"] else 1] += 1
    return cuenta


def _parecidos(elegidos: dict[int, dict], orden: list[int]) -> dict[int, list[tuple[float, int, int]]]:
    """Persona -> [(parte de picks iguales, cuántos, la otra persona)], del más parecido al menos."""
    pares: dict[int, list[tuple[float, int, int]]] = defaultdict(list)
    for i, uno in enumerate(orden):
        for otro in orden[i + 1:]:
            comunes = elegidos[uno].keys() & elegidos[otro].keys()
            if not comunes:
                continue
            iguales = sum(1 for clave in comunes if elegidos[uno][clave] == elegidos[otro][clave])
            pares[uno].append((iguales / len(comunes), iguales, otro))
            pares[otro].append((iguales / len(comunes), iguales, uno))
    lugar = {persona: i for i, persona in enumerate(orden)}
    for lista in pares.values():
        # A la par, primero quien va más arriba en la tabla: así no baila de una vuelta a otra.
        lista.sort(key=lambda par: (-par[0], -par[1], lugar[par[2]]))
    return pares


def _lugares(general: list[dict], numeros: list[int]) -> dict[int, list[int]]:
    """En qué lugar iba cada quien al terminar cada semana, contando empates como la tabla."""
    acumulado = {fila["p"]: 0 for fila in general}
    lugares: dict[int, list[int]] = {fila["p"]: [] for fila in general}
    for numero in numeros:
        for fila in general:
            acumulado[fila["p"]] += int(fila["sem"].get(str(numero)) or 0)
        for persona, total in acumulado.items():
            lugares[persona].append(1 + sum(1 for otro in acumulado.values() if otro > total))
    return lugares


def _porciento(parte: int, total: int) -> int:
    return round(100 * parte / total) if total else 0


def _reconocimientos(gente: dict[int, dict], orden: list[int], perfectas: dict[int, list[int]],
                     cobrado: list[int], pesos: Callable) -> list[dict]:
    """Lo que se presume aunque no pague: {t: título, p: quiénes, x: detalle, v: la cifra}."""
    honores: list[dict] = []

    def agrega(titulo: str, quienes: list[int], detalle: str, valor: str) -> None:
        if 0 < len(quienes) <= _MAXIMO_EMPATADOS:
            honores.append({"t": titulo, "p": quienes, "x": detalle, "v": valor})

    def los_de(medida: Callable[[int], int]) -> tuple[int, list[int]]:
        tope = max(medida(p) for p in orden)
        return tope, [p for p in orden if medida(p) == tope]

    for numero, quienes in sorted(perfectas.items(), reverse=True)[:2]:
        jugados = next(j for n, _, j in gente[quienes[0]]["sem"] if n == numero)
        agrega("Semana perfecta", quienes, f"semana {numero}", f"{jugados} de {jugados}")

    tope, quienes = los_de(lambda p: gente[p]["racha"][0])
    _, desde, hasta = gente[quienes[0]]["racha"]
    if len(quienes) > 1:
        cuando = ""
    elif desde == hasta:
        cuando = f"semana {desde}"
    else:
        cuando = f"semanas {desde} {'y' if hasta == desde + 1 else 'a'} {hasta}"
    agrega("La racha más larga", quienes, cuando, f"{tope} seguidos")

    tope, quienes = los_de(lambda p: gente[p]["lider"])
    if tope:
        agrega("Más tiempo en la punta", quienes, "", "1 semana" if tope == 1 else f"{tope} semanas")

    def subio(p: int) -> int:
        tramo = gente[p]["lug"][_DESDE_REGRESO - 1:]
        return max(tramo) - gente[p]["pos"] if tramo else 0

    tope, quienes = los_de(subio)
    if tope > 0:
        peor = max(gente[quienes[0]]["lug"][_DESDE_REGRESO - 1:])
        detalle = f"del {peor}.º al {gente[quienes[0]]['pos']}.º" if len(quienes) == 1 else ""
        agrega("El regreso", quienes, detalle, "+1 lugar" if tope == 1 else f"+{tope} lugares")

    tope, quienes = los_de(lambda p: gente[p]["minoria"][0])
    if tope:
        agrega("El más valiente", quienes, "contra la mayoría", "1 vez" if tope == 1 else f"{tope} veces")

    tope, quienes = los_de(lambda p: cobrado[p])
    if tope:
        semanas = len(gente[quienes[0]]["ganadas"])
        detalle = "" if len(quienes) > 1 else ("ganó 1 semana" if semanas == 1 else f"ganó {semanas} semanas")
        agrega("Quien más ha cobrado por semana", quienes, detalle, pesos(tope))

    parejas = [(gente[p]["_par"], p) for p in orden if gente[p]["_par"]]
    if parejas:
        (parte, iguales, otro), uno = max(parejas, key=lambda par: (par[0][0], par[0][1], -orden.index(par[1])))
        agrega("Los gemelos", [uno, otro], "", f"{round(100 * parte)}% iguales")
    return honores


def resumen(
    *,
    general: list[dict],
    bloques: list[dict],
    cobrado: list[int],
    finales: dict[int, int],
    pesos: Callable[[int], str],
) -> dict | None:
    """Todo lo de la temporada, listo para la página, o None si apenas empieza.

    `cobrado` y `finales` van en centavos: lo ganado en semanas oficiales por participante y lo
    que le toca (o le tocaría hoy) de la bolsa final. `pesos` escribe un monto en centavos.
    """
    bloques = sorted((b for b in bloques if b["jugadores"]), key=lambda b: b["n"])
    cerradas = [b for b in bloques if b["estado"] == "cerrada"]
    if len(cerradas) < MINIMO_SEMANAS or not general:
        return None

    numeros = [b["n"] for b in bloques]
    completas = {b["n"] for b in cerradas}
    orden = [fila["p"] for fila in general]
    ultimo = max(fila["pos"] for fila in general)
    filas, elegidos = _jugadas(bloques)
    parecidos = _parecidos(elegidos, orden)
    lugares = _lugares(general, numeros)

    gente: dict[int, dict] = {}
    perfectas: dict[int, list[int]] = defaultdict(list)
    for fila in general:
        p = fila["p"]
        suyas = filas[p]
        por_semana: dict[int, list[int]] = {n: [0, 0] for n in numeros}
        for jugada in suyas:
            por_semana[jugada["s"]][0] += jugada["ok"]
            por_semana[jugada["s"]][1] += 1
        sem = [[n, ok, de] for n, (ok, de) in por_semana.items() if de]
        enteras = [s for s in sem if s[0] in completas]
        for numero, ok, de in enteras:
            if ok == de:
                perfectas[numero].append(p)

        equipos = _por_equipo(suyas)
        a_favor = sorted(equipos.items(), key=lambda e: (-e[1][0], e[1][1], e[0]))
        en_contra = sorted(equipos.items(), key=lambda e: (-e[1][1], e[1][0], e[0]))
        contra = [j for j in suyas if j["con"] * 2 < j["de"]]
        raro = min((j for j in contra if j["ok"]), key=lambda j: j["con"], default=None)
        cerca = parecidos.get(p) or []
        de = sum(s[2] for s in sem)
        suma = cobrado[p] + finales.get(p, 0)
        gente[p] = {
            "pos": fila["pos"],
            "total": fila["total"],
            "de": de,
            "pct": _porciento(fila["total"], de),
            # [semana, aciertos, partidos cerrados] de cada semana que jugó.
            "sem": sem,
            "lug": lugares[p],
            "mejor": max(enteras, key=lambda s: (s[1] / s[2], s[1], s[0]), default=None),
            "racha": _racha(suyas),
            "equipo": [a_favor[0][0], *a_favor[0][1]] if a_favor and a_favor[0][1][0] else None,
            "coco": [en_contra[0][0], *en_contra[0][1]] if en_contra and en_contra[0][1][1] else None,
            # [veces que fue con menos de la mitad, cuántas le atinó].
            "minoria": [len(contra), sum(j["ok"] for j in contra)],
            "raro": [raro["s"], raro["eq"], raro["con"], raro["de"]] if raro else None,
            "gemelo": [cerca[0][2], round(100 * cerca[0][0])] if cerca else None,
            "opuesto": [cerca[-1][2], round(100 * cerca[-1][0])] if len(cerca) > 1 else None,
            "lider": sum(1 for n, lugar in zip(numeros, lugares[p]) if lugar == 1 and n in completas),
            "nivel": nivel_de(fila["pos"], ultimo),
            # [semana, lo que cobró, entre cuántos].
            "ganadas": [[b["n"], b["premio"], len(b["ganadores"])] for b in bloques if b["oficial"] and p in b["ganadores"]],
            "final": pesos(finales[p]) if finales.get(p) else "",
            "suma": pesos(suma) if suma else "",
            "_par": cerca[0] if cerca else None,
        }

    honores = _reconocimientos(gente, orden, perfectas, cobrado, pesos)
    atrevido = max(persona["minoria"][0] for persona in gente.values())
    for persona in gente.values():
        del persona["_par"]
    return {
        "jugados": sum(b["cerrados"] for b in bloques),
        "partidos": PARTIDOS_TEMPORADA,
        "semanas": numeros,
        # Con cuántas veces contra la mayoría se es quien más se atreve.
        "atrevido": atrevido,
        # Por índice de participante, igual que `participantes`.
        "gente": [gente.get(p) for p in range(len(cobrado))],
        "honores": honores,
    }
