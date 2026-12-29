"""Genera docs/index.html: un solo archivo, sin servidor y sin recursos externos.

La página lleva JavaScript embebido para los menús, la navegación entre
semanas y las animaciones. No hay CDN, ni hojas de estilo aparte, ni llamadas
de red: toda la temporada viaja dentro del mismo archivo como JSON, y el
navegador solo la dibuja.

El podio y la tabla general se escriben directo en el HTML, así que se ven
aunque el navegador no ejecute nada; las vistas por semana se arman al vuelo.
"""

from __future__ import annotations

import base64
import hashlib
import json
import logging
import re
from decimal import Decimal
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta, timezone
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlsplit

import pandas as pd
from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape

from . import anillos, campo, marca, ocaso, temporada
from .carga import SITIO, TAMANO_MAXIMO
from .enlace import URL_FUNCION
from .equipos import ABREVIATURAS_ESPN
from .espn import ESTADOS_DE_AVISO, URL_SCOREBOARD, ZONA_CDMX, Partido, a_cdmx, ahora_cdmx
from .scoring import (
    ACUMULADO_SEMANAL,
    ACUMULADO_TOTAL,
    PREMIO_SEMANAL,
    REPARTO_FINAL,
    SEMANAS_TEMPORADA,
    ganadores,
    premio_semanal,
    reparto_final,
)

__all__ = [
    "DESARROLLADOR",
    "ETAPA",
    "MARCA",
    "RUTA_SALIDA",
    "TAMANO_PORTADA",
    "como_va_la_semana",
    "descripcion_de_portada",
    "firma_publicada",
    "generar_manifiesto",
    "generar_pagina_de_carga",
    "generar_prueba_de_red",
    "generar_sello_version",
    "quien_va_primero",
    "SemanaRender",
    "UMBRAL_PODIO",
    "UMBRAL_SEMANA",
    "VERSION",
    "generar_html",
]

_log = logging.getLogger(__name__)

RAIZ = Path(__file__).resolve().parents[1]
DIR_PLANTILLAS = Path(__file__).resolve().parent / "plantillas"
#: Fuente de marcador, recortada a mayúsculas y dígitos: en el portal, solo las cifras.
#: Licencia en tipografia/OFL.txt.
RUTA_TIPOGRAFIA = Path(__file__).resolve().parent / "tipografia" / "oswald-recortada.woff2"
RUTA_SALIDA = RAIZ / "docs" / "index.html"

#: Cómo se llama la quiniela.
MARCA = "ANGABAVE"

#: Quién firma el sitio.
DESARROLLADOR = "Angel Barrera"

#: Etapa y versión del portal. En pantalla solo va la versión, en el pie; la etapa viaja
#: en <meta name="version">, donde la lee la prueba de conexión.
#:
#: Esquema: alfa vMAYOR.MENOR.PARCHE
#:   MENOR  sube con cada función nueva visible
#:   PARCHE sube con correcciones
#:   MAYOR  llega a 1 cuando la temporada corra completa sin intervención
ETAPA = "alfa"
VERSION = "v0.44.0"

#: Dos colores por equipo, aclarados para leerse sobre fondo oscuro: el de casa
#: y el de visita. El portal se tiñe con uno u otro según dónde juegue el
#: equipo que elija cada quien.
COLORES_EQUIPO: dict[str, dict[str, str]] = {
    "Cardinals":  {"local": "#C8102E", "visita": "#E8EDF5"},
    "Falcons":    {"local": "#E8383D", "visita": "#D6D9DD"},
    "Ravens":     {"local": "#6B4FD8", "visita": "#FFC547"},
    "Bills":      {"local": "#4A7DFF", "visita": "#E8413C"},
    "Panthers":   {"local": "#0BA0E8", "visita": "#C6CDD2"},
    "Bears":      {"local": "#E8642A", "visita": "#4A6FA8"},
    "Bengals":    {"local": "#FB4F14", "visita": "#E8EDF5"},
    "Browns":     {"local": "#FF6A2A", "visita": "#E8DCC8"},
    "Cowboys":    {"local": "#7FA3E8", "visita": "#C6CDD2"},
    "Broncos":    {"local": "#FB6B1E", "visita": "#6D8FE8"},
    "Lions":      {"local": "#35A7E8", "visita": "#C6CDD2"},
    "Packers":    {"local": "#FFC547", "visita": "#4FA37A"},
    "Texans":     {"local": "#E8455C", "visita": "#6D8FE8"},
    "Colts":      {"local": "#4A93E8", "visita": "#E8EDF5"},
    "Jaguars":    {"local": "#2FC2C9", "visita": "#D7A22A"},
    "Chiefs":     {"local": "#FF3B4E", "visita": "#FFC547"},
    "Chargers":   {"local": "#2BA8FF", "visita": "#FFC72C"},
    "Rams":       {"local": "#FFB020", "visita": "#6D8FE8"},
    "Raiders":    {"local": "#C6CDD2", "visita": "#E8EDF5"},
    "Dolphins":   {"local": "#17C5CC", "visita": "#FF8C2E"},
    "Vikings":    {"local": "#9B6BE8", "visita": "#FFC547"},
    "Patriots":   {"local": "#E85A72", "visita": "#6D8FE8"},
    "Saints":     {"local": "#E3CB94", "visita": "#C6CDD2"},
    "Giants":     {"local": "#6D8FE8", "visita": "#E8455C"},
    "Jets":       {"local": "#2FBF7A", "visita": "#E8EDF5"},
    "Eagles":     {"local": "#16A085", "visita": "#C6CDD2"},
    "Steelers":   {"local": "#FFC72C", "visita": "#C6CDD2"},
    "49ers":      {"local": "#E8503F", "visita": "#E3CB94"},
    "Seahawks":   {"local": "#69BE28", "visita": "#6D8FE8"},
    "Buccaneers": {"local": "#FF3535", "visita": "#C6853F"},
    "Titans":     {"local": "#67A9E8", "visita": "#6D8FE8"},
    "Washington": {"local": "#C8656B", "visita": "#FFC547"},
}


#: Los focos de navidad de cada equipo: 3 o 4 colores ya "prendidos" (un azul marino o un negro no se
#: ven como foco sobre el campo de noche, así que van en su tono encendido). Salen del uniforme de
#: local y de visita, de los alternos y clásicos y del logo, para que ningún equipo quede con una
#: serie triste. Se escogieron a mano; las pruebas solo vigilan que todos se vean prendidos y que no
#: se repitan dentro de un equipo.
FOCOS_EQUIPO: dict[str, list[str]] = {
    "Cardinals":  ["#FF3048", "#FFFFFF", "#FFC72C"],              # rojo, blanco y el amarillo del pico
    "Falcons":    ["#FF3848", "#FFFFFF", "#D5DADF"],              # rojo, blanco y plata
    "Ravens":     ["#8C6BFF", "#F2C14E", "#FFFFFF", "#FF3B4E"],   # morado, oro y el rojo del escudo de Maryland
    "Bills":      ["#3D7BFF", "#FFFFFF", "#FF3348", "#6EC1FF"],   # azul, rojo y el azul claro de 1960
    "Panthers":   ["#1FAAF5", "#FFFFFF", "#C9D1D8", "#7FD3FF"],   # azul pantera, plata y celeste
    "Bears":      ["#FF6A1F", "#FFFFFF", "#4F7DFF", "#FFB066"],   # naranja, azul marino encendido
    "Bengals":    ["#FF6A1F", "#FFFFFF", "#FFA54A", "#FFD18F"],   # naranja de tigre en tres tonos
    "Browns":     ["#FF5A1F", "#FFFFFF", "#C98652", "#FFB07A"],   # naranja y el café encendido, cobre
    "Cowboys":    ["#3D7BFF", "#FFFFFF", "#C9D1D8", "#8FB8FF"],   # azul real del de Acción de Gracias, plata
    "Broncos":    ["#FF6A1F", "#FFFFFF", "#3D7BFF", "#FFA54A"],   # naranja y el azul real del Orange Crush
    "Lions":      ["#1E9BFF", "#FFFFFF", "#C9D1D8", "#7FC8FF"],   # azul Honolulu y plata
    "Packers":    ["#2FA864", "#FFC72C", "#FFFFFF", "#8EDCA5"],   # verde, oro y verde claro
    "Texans":     ["#FF3349", "#FFFFFF", "#4F7DFF", "#33B8F0"],   # rojo, azul y el azul H-Town
    "Colts":      ["#3D8BFF", "#FFFFFF", "#9CCBFF", "#C9D1D8"],   # azul, blanco, celeste y plata
    "Jaguars":    ["#14B8C8", "#F2C14E", "#FFFFFF", "#6FDDE6"],   # verde azulado y oro
    "Chiefs":     ["#FF2A44", "#FFC72C", "#FFFFFF"],              # rojo y oro
    "Chargers":   ["#33A9FF", "#FFC72C", "#FFFFFF", "#8AD3FF"],   # azul polvo y oro sol
    "Rams":       ["#3D7BFF", "#FFC21A", "#FFFFFF", "#8FB8FF"],   # azul real y amarillo sol
    "Raiders":    ["#D9DEE3", "#FFFFFF", "#E8B84A", "#A9B1B6"],   # plata y el oro de los Raiders de 1960
    "Dolphins":   ["#13D3D9", "#FF6A1A", "#FFFFFF", "#2EA6C9"],   # agua, naranja y azul marino encendido
    "Vikings":    ["#8C5CFF", "#FFC72C", "#FFFFFF", "#B79BFF"],   # morado, oro y lila
    "Patriots":   ["#FF3348", "#FFFFFF", "#4F7DFF", "#C9D1D8"],   # rojo del Pat Patriot, azul y plata
    "Saints":     ["#E8C77A", "#FFFFFF", "#FFD166"],              # oro viejo, blanco y oro brillante
    "Giants":     ["#4F7DFF", "#FF3348", "#FFFFFF", "#C9D1D8"],   # azul real, rojo y gris
    "Jets":       ["#22B566", "#FFFFFF", "#86E3AE", "#FFC72C"],   # verde, menta y el oro de los Titans de 1960
    "Eagles":     ["#2ECC71", "#FFFFFF", "#1FA59A", "#C9D1D8"],   # verde Kelly, verde medianoche y plata
    "Steelers":   ["#FFC72C", "#FFFFFF", "#FF3B47", "#3D7BFF"],   # oro y los tres colores del logo
    "49ers":      ["#FF3B35", "#E2C27A", "#FFFFFF"],              # escarlata y oro
    "Seahawks":   ["#7CD63A", "#FFFFFF", "#4F7DFF", "#C9D1D8"],   # verde acción, azul y gris lobo
    "Buccaneers": ["#FF2A2A", "#FF8A1F", "#FFFFFF", "#BFB5A8"],   # rojo, el naranja clásico y peltre
    "Titans":     ["#4BA3F0", "#FF3348", "#FFFFFF", "#A7D8FF"],   # azul Titans, rojo y el celeste de los Oilers
    "Washington": ["#D8395A", "#FFC72C", "#FFFFFF", "#FFE08A"],   # vino encendido y oro
}


# --- contraste --------------------------------------------------------------
#
# Los colores de equipo se usan de dos formas: como texto sobre el fondo oscuro
# del portal y como fondo de la sigla con texto encima. Ninguna de las dos se
# deja al ojo: se calcula el contraste (WCAG) y se corrige si no llega.

#: El --panel más claro de todos los temas, contra el que se mide el texto de color: un
#: color de equipo que aquí se lee, se lee sobre el piso y las hojas de cualquier tema.
FONDO_PANEL = "#212327"
#: Mínimo exigido: 4.5:1, el umbral de WCAG para texto normal.
CONTRASTE_MINIMO = 4.5


def _a_rgb(color: str) -> tuple[float, float, float]:
    color = color.lstrip("#")
    return tuple(int(color[i : i + 2], 16) / 255 for i in (0, 2, 4))


def _luminancia(color: str) -> float:
    def canal(v: float) -> float:
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4

    rojo, verde, azul = (canal(v) for v in _a_rgb(color))
    return 0.2126 * rojo + 0.7152 * verde + 0.0722 * azul


def contraste(uno: str, otro: str) -> float:
    a, b = _luminancia(uno), _luminancia(otro)
    claro, oscuro = max(a, b), min(a, b)
    return (claro + 0.05) / (oscuro + 0.05)


def _aclarar(color: str, paso: float = 0.06) -> str:
    """Empuja un color hacia el blanco sin cambiarle el tono."""
    rojo, verde, azul = _a_rgb(color)
    mezcla = lambda v: min(1.0, v + (1.0 - v) * paso)
    return "#%02X%02X%02X" % tuple(round(mezcla(v) * 255) for v in (rojo, verde, azul))


def legible_sobre_oscuro(color: str, fondo: str = FONDO_PANEL) -> str:
    """Devuelve el color aclarado lo justo para leerse sobre el panel."""
    seguro = color
    for _ in range(30):
        if contraste(seguro, fondo) >= CONTRASTE_MINIMO:
            return seguro
        seguro = _aclarar(seguro)
    return seguro


def texto_encima(color: str) -> str:
    """Negro o blanco, el que contraste mejor sobre ese color."""
    return "#070B12" if contraste(color, "#070B12") >= contraste(color, "#FFFFFF") else "#FFFFFF"


def paleta_equipos() -> dict[str, dict[str, str]]:
    """Colores de equipo listos para usar, ya verificados."""
    salida: dict[str, dict[str, str]] = {}
    for equipo, colores in COLORES_EQUIPO.items():
        entrada: dict[str, str] = {}
        for donde, color in colores.items():
            seguro = legible_sobre_oscuro(color)
            entrada[donde] = seguro
            entrada[donde + "_texto"] = texto_encima(seguro)
        salida[equipo] = entrada
    return salida


# --- temas -------------------------------------------------------------------
#
# El portal es un campo de noche: pasto casi negro con líneas de cal y luces de
# estadio arriba, y encima superficies de vidrio esmerilado (translúcidas y con
# grano). Elegir equipo tiñe fondo, superficies y bordes con su color.
#
# Nada de eso se deja al ojo: cada texto se mide contra lo más claro que puede
# quedar detrás —el panel opaco, el vidrio sobre la parte más iluminada del
# campo y el campo mismo— y se aclara hasta que cumpla.

#: El portal sin equipo: casi negro, con un dejo del pasto de noche. Superficies
#: planas: la profundidad la dan la luz del campo y las líneas, no sombras ni relieves.
BASE_CAMPO: dict[str, str] = {
    "bg": "#060A08", "bg2": "#0A100D",
    "panel": "#101613", "panel2": "#171E1A", "panel3": "#202823",
    "linea": "#1E2622", "linea2": "#2E3833",
}

#: Base neutra sobre la que se mezcla el color de un equipo.
BASE_TEMA: dict[str, str] = {
    "bg": "#08090B", "bg2": "#0C0E11",
    "panel": "#121417", "panel2": "#191C20", "panel3": "#22262B",
    "linea": "#212429", "linea2": "#31353B",
}

#: Cuánto color del equipo lleva cada superficie. Apenas un dejo: el equipo se
#: nota en el acento y en la luz del campo, sin que el texto pierda contraste.
FUERZA_TEMA: dict[str, float] = {
    "bg": 0.05, "bg2": 0.07, "panel": 0.07, "panel2": 0.09,
    "panel3": 0.12, "linea": 0.16, "linea2": 0.24,
}

#: Los textos y el contraste mínimo de cada uno (WCAG: 7 es AAA y 4.5 es AA). Hasta
#: el más tenue cumple 4.5: el texto chico también lo lee gente de cuarenta.
_TEXTOS = {"txt": ("#F2F4F7", 7.0), "tenue": ("#A6ADB7", 6.0), "tenue2": ("#808994", 4.5)}
#: Los mismos, con un dejo verde para el campo.
_TEXTOS_CAMPO = {"txt": ("#F3F6F4", 7.0), "tenue": ("#A7B1AB", 6.0), "tenue2": ("#818C86", 4.5)}

#: Colores con significado (acierto, fallo, en vivo y el oro de los premios). No
#: se tiñen, pero se miden en cada tema y se aclaran ahí donde no lleguen.
SEMANTICOS: dict[str, str] = {"verde": "#34D680", "rojo": "#FF6B61", "vivo": "#FF453A", "oro": "#FFD60A"}
CONTRASTE_SEMANTICO = 4.5

#: El amarillo de la línea de primera y diez: el acento del portal sin equipo.
ACENTO_CAMPO = "#FFD60A"
#: Cuánto tapan el encabezado y la barra de abajo (1 sería opaco).
OPACIDAD_CRISTAL = 0.78
#: La luz del estadio en su punto más fuerte: color y opacidad.
LUZ_ESTADIO = ("#3DDC97", 0.16)
#: Con equipo, la luz es de su color.
LUZ_EQUIPO = 0.20
#: Lo que aclaran, juntas, las franjas del pasto y las líneas de cal.
CAL_CAMPO = 0.03


#: Los colores del campo sin equipo: verde noche con la palabra en amarillo.
PINTURA_CAMPO: dict[str, str] = {
    "--pasto": "#07301D", "--pasto-luz": "#0C5F38", "--cal": "#205842", "--cal2": "#1A4B37",
    "--primera": "#FFD60A", "--primera2": "#554A07", "--scrim": "#2F8BFF", "--scrim2": "#1B4590",
    "--zona": "#06221A", "--letra": "#F3F6F4", "--haz": "#CFFFE6", "--grada": "#0B1814",
}
#: La recta final: el mismo estadio al atardecer. El piso es un morado de anochecer y la luz,
#: la de un sol bajo. Se mide igual que los demás.
BASE_OCASO: dict[str, str] = {
    "bg": "#120A15", "bg2": "#180E1B",
    "panel": "#1D1220", "panel2": "#261829", "panel3": "#2F2033",
    "linea": "#302135", "linea2": "#4A364D",
}
_TEXTOS_OCASO = {"txt": ("#FFF4E6", 7.0), "tenue": ("#CDB9BB", 6.0), "tenue2": ("#A8929A", 4.5)}
LUZ_OCASO = ("#FF9A4C", 0.16)
ACENTO_OCASO = "#FFC247"
#: El pasto a contraluz: dorado cerca del sol y casi negro acá abajo. La zona de anotación, de
#: vino a naranja quemado; con equipo, la zona es la suya y el pasto se queda dorado.
PINTURA_OCASO: dict[str, str] = {
    "--pasto": "#1E210F", "--pasto-luz": "#565019", "--cal": "#6B5D31", "--cal2": "#5D5029",
    "--primera": "#FFC247", "--primera2": "#5F4712", "--scrim": "#9A86FF", "--scrim2": "#4B4183",
    "--zona": "#5E1727", "--poza": "#BF4527", "--letra": "#FFF0DA", "--haz": "#FFD9A0", "--grada": "#1A0F1D",
}
#: Lo más claro que el campo deja detrás de un texto, por tema: cuanto más oscuro,
#: menos hay que aclarar el acento del equipo para que siga siendo su color.
LUZ_CAL_EQUIPO = 0.062


def mezclar(fondo: str, tinte: str, fuerza: float) -> str:
    """Mezcla dos colores; `fuerza` es cuánto pesa el tinte."""
    a, b = _a_rgb(fondo), _a_rgb(tinte)
    return "#%02X%02X%02X" % tuple(
        round((x + (y - x) * fuerza) * 255) for x, y in zip(a, b)
    )


def _rgba(color: str, alfa: float) -> str:
    """El color con transparencia, en hexadecimal de ocho cifras (#RRGGBBAA).

    Pesa la mitad que rgba(): van 128 temas dentro de la página.
    """
    return "#%s%02X" % (color.lstrip("#").upper(), round(alfa * 255))


def fondos_de_prueba(tema: dict[str, str], luz: str, alfa: float) -> list[str]:
    """Lo más claro que puede quedar detrás de un texto en este tema.

    El campo bajo la luz (con su franja y su cal), el cristal encima de ese campo,
    las superficies y la fila resaltada de quien eligió su nombre.
    """
    campo = mezclar(mezclar(tema["--bg"], luz, alfa), "#FFFFFF", CAL_CAMPO)
    cristal = mezclar(campo, tema["--bg"], OPACIDAD_CRISTAL)
    fondos = [campo, cristal, tema["--panel"], tema["--panel2"], tema["--panel3"]]
    if "--fila-yo" in tema:
        fondos.append(tema["--fila-yo"])
    return fondos


def _hasta_que_se_lea(color: str, fondos: list[str], minimo: float) -> str:
    """Aclara el color lo justo para que cumpla contra todos los fondos."""
    seguro = color
    for _ in range(60):
        if all(contraste(seguro, fondo) >= minimo for fondo in fondos):
            return seguro
        seguro = _aclarar(seguro)
    return seguro


def _con_luz(color: str, objetivo: float) -> str:
    """El mismo tono, oscurecido hasta la luminancia que se pide."""
    claro, oscuro = 0.0, 1.0
    for _ in range(14):
        medio = (claro + oscuro) / 2
        if _luminancia(mezclar(color, "#000000", medio)) > objetivo:
            claro = medio
        else:
            oscuro = medio
    return mezclar(color, "#000000", oscuro)


def _saturacion(color: str) -> float:
    canales = _a_rgb(color)
    return (max(canales) - min(canales)) / max(max(canales), 0.001)


def fondos_campo(tema: dict[str, str]) -> list[str]:
    """Lo más claro que el campo puede dejar detrás de un texto, en cualquier punto:
    las líneas, las cifras, las dos líneas de la transmisión y el pasto con su luz."""
    return [tema[v] for v in ("--cal", "--cal2", "--primera2", "--scrim2", "--pasto-luz")]


def _textos_sobre_campo(tema: dict[str, str]) -> dict[str, str]:
    """Los textos que van encima del campo, verificados contra lo más claro que les queda detrás."""
    fondos = fondos_campo(tema)
    return {
        "--sobre-campo": _hasta_que_se_lea("#D9E1DC", fondos, CONTRASTE_MINIMO),
        "--acento-campo": _hasta_que_se_lea(tema["--acento"], fondos, CONTRASTE_MINIMO),
        "--vivo-campo": _hasta_que_se_lea(tema.get("--vivo", SEMANTICOS["vivo"]), fondos, CONTRASTE_MINIMO),
    }


def _pintura_de_equipo(color: str, acento: str) -> dict[str, str]:
    """El mismo estadio con las luces y la zona de anotación del equipo."""
    gris = _saturacion(color) < 0.18
    # Un color muy claro no aguanta letras blancas encima: la zona se oscurece y la
    # palabra se pinta de ese color. Con los demás, la zona es del equipo y la letra blanca.
    claro = gris or _luminancia(color) > 0.42
    azulado = _a_rgb(color)[2] > 0.55 and _a_rgb(color)[2] >= _a_rgb(color)[0] and not gris
    pintura = {
        "--pasto": _con_luz(color, 0.016),
        "--pasto-luz": _con_luz(color, 0.052),
        "--cal": _con_luz(mezclar(color, "#FFFFFF", 0.3), LUZ_CAL_EQUIPO),
        "--cal2": _con_luz(mezclar(color, "#FFFFFF", 0.3), LUZ_CAL_EQUIPO * 0.72),
        "--primera": acento,
        "--primera2": _con_luz(acento, LUZ_CAL_EQUIPO),
        "--scrim": "#7FE0FF" if azulado else "#2F8BFF",
        "--scrim2": _con_luz("#7FE0FF" if azulado else "#2F8BFF", LUZ_CAL_EQUIPO),
        "--zona": _con_luz(color, 0.012 if claro else 0.13),
        "--letra": color if claro else "#FFFFFF",
        "--haz": mezclar(color, "#FFFFFF", 0.72),
        "--grada": _con_luz(color, 0.01),
    }
    return pintura


def _acabado(tema: dict[str, str], luz: str, alfa: float, textos: dict) -> dict[str, str]:
    """Cristal, luz y textos verificados para un tema que ya trae sus superficies."""
    tema["--cristal"] = _rgba(tema["--bg"], OPACIDAD_CRISTAL)
    tema["--resplandor"] = _rgba(luz, alfa)
    # Tu fila es un escalón más clara, nunca un color: lo tuyo lo dice la raya de acento.
    tema["--fila-yo"] = tema["--panel2"]

    fondos = fondos_de_prueba(tema, luz, alfa)
    tema["--acento"] = _hasta_que_se_lea(tema["--acento"], fondos, CONTRASTE_MINIMO)
    for nombre, (color, minimo) in textos.items():
        tema["--" + nombre] = _hasta_que_se_lea(color, fondos, minimo)
    for nombre, color in SEMANTICOS.items():
        seguro = _hasta_que_se_lea(color, fondos, CONTRASTE_SEMANTICO)
        if seguro != color:
            tema["--" + nombre] = seguro
    return tema


def tema_campo() -> dict[str, str]:
    """El portal sin equipo: negro, luz de estadio y la línea amarilla, ya verificado."""
    tema = {"--" + nombre: color for nombre, color in BASE_CAMPO.items()}
    tema["--acento"] = ACENTO_CAMPO
    tema = _acabado(tema, *LUZ_ESTADIO, _TEXTOS_CAMPO)
    tema.update(PINTURA_CAMPO)
    tema.update(_textos_sobre_campo(tema))
    return tema


def se_lee(tema: dict[str, str], luz: str, alfa: float) -> bool:
    """¿Cumple cada texto del tema contra todo lo que le puede quedar detrás?"""
    fondos = fondos_de_prueba(tema, luz, alfa)
    minimos = {"--" + nombre: minimo for nombre, (_, minimo) in _TEXTOS.items()}
    minimos["--acento"] = CONTRASTE_MINIMO
    if any(contraste(tema[v], f) < m for v, m in minimos.items() for f in fondos):
        return False
    return all(
        contraste(tema.get("--" + nombre, color), f) >= CONTRASTE_SEMANTICO
        for nombre, color in SEMANTICOS.items() for f in fondos
    )


def tema_ocaso() -> dict[str, str]:
    """El portal sin equipo en la recta final, ya verificado."""
    tema = {"--" + nombre: color for nombre, color in BASE_OCASO.items()}
    tema["--acento"] = ACENTO_OCASO
    tema = _acabado(tema, *LUZ_OCASO, _TEXTOS_OCASO)
    tema.update(PINTURA_OCASO)
    tema.update(_textos_sobre_campo(tema))
    return tema


def tema_equipo(acento: str, ocaso: bool = False) -> dict[str, str]:
    """Paleta completa a partir del color del equipo, ya verificada.

    En la recta final (`ocaso`) las superficies parten del morado del anochecer, la luz es la
    del sol para todos y del equipo quedan el acento y la zona de anotación.

    Devuelve las variables CSS tal cual las aplica el navegador. Con los colores
    muy claros (la visita blanca o plateada de varios equipos) teñir a la fuerza
    de siempre aclara tanto el fondo que ni el blanco alcanza a leerse: ahí el
    tinte se baja de diez en diez por ciento hasta que todo cumple.
    """
    textos = _TEXTOS_OCASO if ocaso else _TEXTOS
    for paso in range(10):
        escala = 1 - paso * 0.1
        luz, alfa = LUZ_OCASO if ocaso else (acento, LUZ_EQUIPO * escala)
        tema = {
            # Al atardecer el equipo tiñe la mitad: el piso tiene que seguir siendo de anochecer.
            "--" + nombre: mezclar(base, acento, FUERZA_TEMA[nombre] * escala * (0.5 if ocaso else 1))
            for nombre, base in (BASE_OCASO if ocaso else BASE_TEMA).items()
        }
        # Al teñir, el panel queda más claro que la base neutra, así que el acento
        # se mide contra ESE panel y no contra el original.
        tema["--acento"] = legible_sobre_oscuro(acento, tema["--panel"])

        # El botón principal se viste del equipo, con su texto legible encima.
        tema["--pastilla"] = tema["--acento"]
        tema["--pastilla-txt"] = texto_encima(tema["--acento"])
        tema = _acabado(tema, luz, alfa, textos)
        if se_lee(tema, luz, alfa):
            break
    pintura = _pintura_de_equipo(acento, tema["--acento"])
    if ocaso:
        de_todos = ("--pasto", "--pasto-luz", "--cal", "--cal2", "--haz", "--grada")
        pintura.update({variable: PINTURA_OCASO[variable] for variable in de_todos})
        # El sol le pega a la zona de anotación, pero sus letras se tienen que leer.
        pintura["--poza"] = mezclar(pintura["--zona"], LUZ_OCASO[0], 0.22)
    tema.update(pintura)
    tema.update(_textos_sobre_campo(tema))
    return tema


@lru_cache(maxsize=2)
def temas_equipos(ocaso: bool = False) -> dict[str, dict[str, dict[str, str]]]:
    """Un tema por equipo y por dónde juega (casa o visita)."""
    paleta = paleta_equipos()
    return {
        equipo: {donde: tema_equipo(colores[donde], ocaso) for donde in ("local", "visita")}
        for equipo, colores in paleta.items()
    }


def _siglas() -> dict[str, str]:
    """Nombre de la quiniela -> abreviatura canónica, para el marcador.

    El catálogo trae variantes (JAC y JAX son Jaguars); se queda la primera,
    que es la forma principal.
    """
    salida: dict[str, str] = {}
    for abreviatura, nombre in ABREVIATURAS_ESPN.items():
        salida.setdefault(nombre, abreviatura)
    return salida

#: Partidos cerrados en la temporada antes de mostrar el podio. Con dos o tres
#: juegos todo el mundo va empatado y un podio ahí no dice nada.
UMBRAL_PODIO = 16

#: Partidos cerrados de una semana antes de hablar de su ganador. Con uno o dos
#: juegos no hay nada que proyectar.
UMBRAL_SEMANA = 8

#: A partir de cuántos empatados se deja de enlistar nombres y solo se cuenta.
MAXIMO_NOMBRES = 3
#: En el podio caben más: es el lugar donde la gente viene a buscar su nombre.
MAXIMO_NOMBRES_PODIO = 6

#: La imagen de la vista previa al compartir el enlace.
TAMANO_PORTADA = (1200, 630)

#: Cada cuántos segundos el navegador pide a ESPN marcador y jugada mientras hay un partido
#: corriendo. Sin ninguno en juego, la página pregunta una vez por minuto.
SEGUNDOS_VIVO = 20

#: La copia guardada en el teléfono (sw.js): con mala señal se abre la última página completa
#: que llegó. En False, sw.js se da de baja solo, borra la copia y la página deja de registrarlo.
TRABAJADOR = True
#: Cuánto espera el teléfono a que la red entregue la página completa antes de abrir la copia.
ESPERA_COPIA_MS = 3500
#: El nombre de la copia en el teléfono. Cambiarlo tira las copias anteriores.
CAJA_COPIA = "angabave-pagina-v1"

#: A dónde se mandan los picks. Lo usa el generador de imagen del sitio.
CORREO_ORGANIZADOR = "quinielanfl@hotmail.com"

#: Los picks se reciben hasta las 23:59 del día anterior al primer partido de
#: cada tanda: la del jueves cierra el miércoles, la del domingo el sábado.
HORA_CIERRE = 23, 59

#: Con un partido en curso y sin novedades, cada cuánto se avisa que el cálculo
#: sigue vivo. Solo se reescribe version.json, y la página no se recarga por eso.
MINUTOS_LATIDO = 20

#: A partir de cuántos minutos sin recalcular se avisa que la tabla va vieja.
#: Con partidos abiertos, quedarse callado es el peor modo de falla. Deja lugar
#: para que un latido llegue tarde: 20 de latido, unos 3 de publicar y hasta 10
#: del caché de Pages.
MINUTOS_REZAGO = 35

#: ESPN describe el estado en inglés; aquí se traduce lo que puede aparecer.
ESTADOS = {
    "Final": "Final",
    "Final/OT": "Final/TE",
    "In Progress": "En curso",
    "End of Period": "Fin del periodo",
    "Halftime": "Medio tiempo",
    "Scheduled": "Por jugar",
    "Postponed": "Pospuesto",
    "Delayed": "Demorado",
    "Canceled": "Cancelado",
    "Suspended": "Suspendido",
}

_DIAS = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]
_DIAS_LARGOS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
_MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


@dataclass(slots=True)
class SemanaRender:
    """Todo lo que la página necesita saber de una semana."""

    numero: int
    partidos: list[Partido]
    #: Vacío mientras no se haya subido el Excel de esa semana.
    picks: dict[str, list[str]] = field(default_factory=dict)
    tabla: pd.DataFrame | None = None
    #: participante -> {"gana_solo": n, "empata": n}, solo si quedan pendientes.
    panorama: dict[str, dict[str, int]] | None = None
    #: Partidos de esa semana de la NFL que la quiniela todavía no tiene. El
    #: organizador reparte por tandas, así que la hoja del jueves llega días
    #: antes que la del resto y la semana se publica a medias.
    faltantes: list[Partido] = field(default_factory=list)

    @property
    def cerrados(self) -> int:
        return sum(1 for partido in self.partidos if partido.finalizado)

    @property
    def total(self) -> int:
        """Los de la jornada completa, tenga o no la quiniela sus picks."""
        return len(self.partidos) + len(self.faltantes)

    @property
    def pendientes(self) -> int:
        return self.total - self.cerrados

    @property
    def estado(self) -> str:
        if not self.picks:
            return "pendiente"
        if self.cerrados == self.total:
            return "cerrada"
        return "en_vivo"


#: Lo que dice un partido mientras la NFL no le pone hora.
SIN_HORA = "Hora por definir"


def _fecha_larga(momento: datetime) -> str:
    return f"{momento.day} {_MESES[momento.month - 1]} {momento.year}, {momento.strftime('%H:%M')}"


def _fecha_corta(momento: datetime) -> str:
    return f"{_DIAS[momento.weekday()]} {momento.day} · {momento.strftime('%H:%M')}"


def _describir(partido: Partido) -> dict:
    """Un partido, listo para la plantilla."""
    if partido.finalizado:
        estado = "Empate" if partido.empatado else ESTADOS.get(partido.estado, "Final")
    elif partido.sin_hora:
        estado = SIN_HORA
    elif partido.estado == "Scheduled" and partido.inicio is not None:
        estado = _fecha_corta(a_cdmx(partido.inicio))
    else:
        estado = ESTADOS.get(partido.estado, partido.estado)

    if partido.finalizado:
        gana = "x" if partido.empatado else ("v" if partido.ganador == partido.visitante else "l")
    elif partido.lider is not None:
        gana = "v" if partido.lider == partido.visitante else "l"
    else:
        gana = None

    en_juego = not partido.finalizado and partido.estado != "Scheduled"
    # Mientras la NFL no fija la hora, la que trae ESPN es relleno: no se publica.
    inicio = None if partido.sin_hora else partido.inicio
    local = a_cdmx(inicio)
    return {
        # Etiqueta del horario: así los partidos se agrupan como se vive la
        # jornada, por bloques, en vez de en una lista plana de dieciséis.
        "grupo": f"{_DIAS_LARGOS[local.weekday()]} {local.day} · {local.strftime('%H:%M')}"
        if local else SIN_HORA,
        # Marca de tiempo para ordenar los bloques cronológicamente.
        "t": int(inicio.timestamp()) if inicio else 0,
        "v": partido.visitante,
        "l": partido.local,
        "mv": partido.marcador_visitante if (partido.finalizado or en_juego) else None,
        "ml": partido.marcador_local if (partido.finalizado or en_juego) else None,
        "e": estado,
        "g": gana,
        "cerrado": partido.finalizado,
        "vivo": en_juego,
    }


def _dia_de(partido: Partido) -> date:
    """El día en que se juega, en CDMX.

    Sin hora definida, ESPN pone las 00:00 del este de ese día: en CDMX todavía
    es la víspera y un domingo por definir pasaría por sábado. Esas 00:00 caen
    el mismo día en UTC, así que ahí el día se lee en UTC.
    """
    if partido.sin_hora:
        return partido.inicio.astimezone(timezone.utc).date()
    return a_cdmx(partido.inicio).date()


def _tandas(partidos: list[Partido]) -> list[dict]:
    """Agrupa la jornada en tandas y calcula hasta cuándo se reciben picks.

    El organizador cierra a las 23:59 del día anterior al primer partido de
    cada tanda: los de jueves cierran el miércoles, y los de domingo y lunes
    cierran el sábado. Se separa en "antes del domingo" y "del domingo en
    adelante", que es como está armado el calendario de la NFL. Si en una tanda
    ningún partido tiene hora todavía, su cierre se avisa como por confirmar.
    """
    con_fecha = [p for p in partidos if p.inicio is not None]
    if not con_fecha:
        return []

    def es_entre_semana(partido: Partido) -> bool:
        # weekday(): lunes=0 … domingo=6. Antes del domingo y después del lunes.
        return _dia_de(partido).weekday() not in (6, 0)

    tandas = []
    for orden, grupo in enumerate((
        [p for p in con_fecha if es_entre_semana(p)],
        [p for p in con_fecha if not es_entre_semana(p)],
    ), start=1):
        if not grupo:
            continue
        # Los que no tienen hora van al final de su tanda.
        grupo = sorted(grupo, key=lambda p: (p.sin_hora, p.inicio))
        cierre = datetime.combine(
            min(_dia_de(p) for p in grupo) - timedelta(days=1), time(*HORA_CIERRE), ZONA_CDMX
        )
        texto = (
            f"{_DIAS_LARGOS[cierre.weekday()].lower()} {cierre.day} "
            f"de {_MESES[cierre.month - 1]} a las {cierre.strftime('%H:%M')}"
        )
        por_confirmar = all(p.sin_hora for p in grupo)
        tandas.append(
            {
                "cierre": cierre.isoformat(),
                "cierre_texto": texto + (" (por confirmar)" if por_confirmar else ""),
                "claves": [p.clave for p in grupo],
                # 1 = antes del domingo, 2 = del domingo en adelante: identifica la tanda
                # aunque la semana llegue a medias.
                "orden": orden,
                "por_confirmar": por_confirmar,
            }
        )
    return tandas


def _accion_de_gracias(anio: int) -> date:
    """El Día de Acción de Gracias: el cuarto jueves de noviembre."""
    primero = date(anio, 11, 1)
    return primero + timedelta(days=(3 - primero.weekday()) % 7 + 21)


#: Con qué semana en la mesa puede empezar la recta final, y desde qué día: pasada la Navidad.
SEMANA_RECTA_FINAL = 16
_DIA_RECTA_FINAL = (12, 26)


def _amanece_la_recta_final(anio: int) -> datetime:
    return datetime(anio, *_DIA_RECTA_FINAL, 6, 0, tzinfo=ZONA_CDMX)


def es_recta_final(semanas: list[SemanaRender], anio: int, momento: datetime) -> bool:
    """¿El portal ya va de atardecer? Desde el 26 de diciembre y hasta que arranque otra temporada.

    Pide además la semana 16: así una temporada recién empezada nunca se ve como despedida.
    """
    jugadas = [semana.numero for semana in semanas if semana.picks]
    return bool(jugadas) and max(jugadas) >= SEMANA_RECTA_FINAL and momento >= _amanece_la_recta_final(anio)


def _fiestas(semanas: list[SemanaRender], anio: int, recta_final: bool = False) -> list[dict]:
    """Las temporadas con diseño propio, en orden de preferencia: si dos caen el mismo día, manda la primera.

    Acción de Gracias es su semana (la que trae partidos el cuarto jueves de noviembre), del lunes
    hasta las 06:00 del día siguiente al último partido. Navidad va del 15 de noviembre a las 06:00
    del 26 de diciembre, con las semanas que arrancan en ese tramo, menos la de Acción de Gracias. Las
    semanas sirven para la boleta y el confeti; las fechas, para lo demás. El navegador compara con
    su reloj, así que entran y se van solas.

    La recta final es aparte: la decide Python al generar la página (`es_recta_final`), porque cambia
    hasta los colores. Mientras dura es la única, y su boleta es la de las semanas que faltaban.
    """
    if recta_final:
        amanece = _amanece_la_recta_final(anio)
        return [{
            "clave": "recta-final",
            "semanas": list(range(SEMANA_RECTA_FINAL + 1, SEMANAS_TEMPORADA + 1)),
            "desde": int(amanece.timestamp()),
            "hasta": int(amanece.replace(year=anio + 1).timestamp()),
        }]
    fiestas = []
    dia = _accion_de_gracias(anio)
    de_gracias = None
    for semana in semanas:
        dias = [_dia_de(p) for p in semana.partidos if p.inicio is not None]
        if dia in dias:
            de_gracias = semana.numero
            fiestas.append({
                "clave": "accion-de-gracias",
                "semanas": [semana.numero],
                "dia": dia.isoformat(),
                "desde": int(datetime.combine(dia - timedelta(days=3), time(0, 0), ZONA_CDMX).timestamp()),
                "hasta": int(datetime.combine(max(dias) + timedelta(days=1), time(6, 0), ZONA_CDMX).timestamp()),
            })
            break
    desde, hasta = date(anio, 11, 15), date(anio, *_DIA_RECTA_FINAL)
    navidenas = []
    for semana in semanas:
        dias = [_dia_de(p) for p in semana.partidos if p.inicio is not None]
        if dias and semana.numero != de_gracias and desde <= min(dias) < hasta:
            navidenas.append(semana.numero)
    fiestas.append({
        "clave": "navidad",
        "semanas": navidenas,
        "desde": int(datetime.combine(desde, time(0, 0), ZONA_CDMX).timestamp()),
        "hasta": int(datetime.combine(hasta, time(6, 0), ZONA_CDMX).timestamp()),
    })
    return fiestas


def _orden_nfl(partidos: list[Partido]) -> list[int]:
    """Índices de los partidos en el orden oficial de la jornada.

    La NFL publica la semana por hora de inicio —jueves, domingo temprano,
    domingo tarde, domingo por la noche, lunes— y así la lee todo el mundo. El
    Excel del organizador los trae en otro orden y ESPN en un tercero, así que
    aquí se fija uno solo. El orden del archivo queda de desempate, para que
    dos partidos a la misma hora no se muevan de una semana a otra. Los que
    todavía no tienen hora van al final.
    """
    return sorted(
        range(len(partidos)),
        key=lambda i: (
            partidos[i].inicio.timestamp() if partidos[i].inicio and not partidos[i].sin_hora else float("inf"),
            i,
        ),
    )


def _datos_semana(semana: SemanaRender, indice_global: dict[str, int]) -> dict:
    """Arma el bloque JSON de una semana, ya en el orden de la NFL."""
    orden = _orden_nfl(semana.partidos)
    partidos = [semana.partidos[i] for i in orden]

    jugadores = list(semana.picks)
    # Los picks se reordenan junto con los partidos: cada fila sigue alineada.
    matriz = [
        [1 if picks[i] == semana.partidos[i].local else 0 for i in orden]
        for picks in semana.picks.values()
    ]

    bloque = {
        "n": semana.numero,
        "estado": semana.estado,
        "cerrados": semana.cerrados,
        "total": semana.total,
        "partidos": [_describir(partido) for partido in partidos],
        "jugadores": [indice_global[nombre] for nombre in jugadores],
        "picks": matriz,
        "tabla": [],
        "panorama": {},
        "ganadores": [],
        "oficial": False,
    }

    if semana.tabla is not None:
        bloque["tabla"] = [
            {
                "p": indice_global[fila["participante"]],
                "pos": int(fila["posicion"]),
                "f": int(fila["firme"]),
                "e": int(fila["errores"]),
            }
            for fila in semana.tabla.to_dict("records")
        ]

    bloque["tandas"] = _tandas(partidos)
    # Los que todavía no llegan siguen necesitando picks: el generador tiene que
    # seguir ahí aunque la semana ya esté a medias en el sitio.
    por_entregar = [p for p in semana.faltantes if not p.finalizado]
    por_entregar = [por_entregar[i] for i in _orden_nfl(por_entregar)]
    bloque["por_entregar"] = [_describir(partido) for partido in por_entregar]
    bloque["tandas_por_entregar"] = _tandas(por_entregar)
    bloque["proyectable"] = semana.cerrados >= UMBRAL_SEMANA
    bloque["umbral"] = UMBRAL_SEMANA
    if semana.tabla is not None and not semana.tabla.empty and bloque["proyectable"]:
        primeros = ganadores(semana.tabla)
        bloque["ganadores"] = [indice_global[nombre] for nombre in primeros]
        bloque["oficial"] = semana.estado == "cerrada"
        cada_uno = premio_semanal(len(primeros))
        bloque["premio"] = _pesos(cada_uno)
        bloque["premio_total"] = _pesos(PREMIO_SEMANAL)

    if semana.panorama:
        bloque["combinaciones"] = 2**semana.pendientes
        bloque["panorama"] = {
            str(indice_global[nombre]): [
                valores["gana_solo"],
                valores["empata"],
                # Resultados que le hacen falta: [partido, equipo que debe ganar].
                [[clave, equipo] for clave, equipo in valores.get("requiere", {}).items()],
            ]
            for nombre, valores in semana.panorama.items()
            if valores["gana_solo"] or valores["empata"]
        }
    return bloque


#: El dominio con el que se identifican los eventos del calendario.
DOMINIO_EVENTOS = "vegeeks.github.io"

#: Cuánto dura el evento del recordatorio: arranca una hora antes del cierre.
_HORA_ANTES = timedelta(hours=1)


def _semana_con_picks_abiertos(bloques: list[dict], activa: int | None, momento: datetime) -> tuple[dict, list[dict]] | None:
    """La semana y las tandas que ofrece el generador de picks, igual que en el navegador."""
    def abiertas(tandas: list[dict]) -> list[dict]:
        return [t for t in tandas if datetime.fromisoformat(t["cierre"]) > momento]

    actual = next((b for b in bloques if b["n"] == activa), None)
    if actual and actual["por_entregar"] and abiertas(actual["tandas_por_entregar"]):
        return actual, abiertas(actual["tandas_por_entregar"])
    siguiente = next((b for b in bloques if b["estado"] == "pendiente"), None)
    if siguiente and abiertas(siguiente["tandas"]):
        return siguiente, abiertas(siguiente["tandas"])
    return None


def _plan_recordatorio(bloques: list[dict], activa: int | None, momento: datetime) -> dict | None:
    """Qué eventos lleva el archivo de recordatorio. Solo tandas con hora de cierre definida."""
    elegida = _semana_con_picks_abiertos(bloques, activa, momento)
    if not elegida:
        return None
    bloque, tandas = elegida
    tandas = [
        {"orden": t["orden"], "cierre": t["cierre"], "partidos": len(t["claves"])}
        for t in tandas
        if not t["por_confirmar"]
    ]
    if not tandas:
        return None
    return {"semana": bloque["n"], "archivo": f"recordatorio-s{bloque['n']}.ics", "tandas": tandas}


def _plegar_ics(linea: str) -> str:
    """Parte la línea en trozos de 75 octetos como máximo, sin cortar un carácter a la mitad."""
    trozos, actual, octetos = [], "", 0
    for caracter in linea:
        largo = len(caracter.encode("utf-8"))
        # La continuación empieza con un espacio, que también cuenta.
        if octetos + largo > (75 if not trozos else 74):
            trozos.append(actual)
            actual, octetos = "", 0
        actual += caracter
        octetos += largo
    trozos.append(actual)
    return "\r\n ".join(trozos)


def _texto_ics(texto: str) -> str:
    return texto.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def _utc_ics(momento: datetime) -> str:
    return momento.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def contenido_recordatorio(plan: dict, correo: str = CORREO_ORGANIZADOR) -> str:
    """El iCalendar de una semana: un evento por tanda, con dos avisos. No lleva la hora de ahora."""
    hora = f"{HORA_CIERRE[0]:02d}:{HORA_CIERRE[1]:02d}"
    lineas = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//ANGABAVE//Quiniela NFL//ES", "CALSCALE:GREGORIAN", "METHOD:PUBLISH"]
    for tanda in plan["tandas"]:
        cierre = datetime.fromisoformat(tanda["cierre"])
        n = tanda["partidos"]
        resumen = f"Cierran los picks · semana {plan['semana']} ({n} partido{'' if n == 1 else 's'})"
        descripcion = f"Manda tu imagen a {correo} antes de las {hora}. {SITIO}#picks"
        lineas += [
            "BEGIN:VEVENT",
            f"UID:angabave-s{plan['semana']}-t{tanda['orden']}@{DOMINIO_EVENTOS}",
            f"DTSTAMP:{_utc_ics(cierre)}",
            f"DTSTART:{_utc_ics(cierre - _HORA_ANTES)}",
            f"DTEND:{_utc_ics(cierre)}",
            f"SUMMARY:{_texto_ics(resumen)}",
            f"DESCRIPTION:{_texto_ics(descripcion)}",
            f"URL:{SITIO}#picks",
            "BEGIN:VALARM",
            "ACTION:DISPLAY",
            f"DESCRIPTION:{_texto_ics(resumen)}",
            "TRIGGER:-PT2H",
            "END:VALARM",
            "BEGIN:VALARM",
            "ACTION:DISPLAY",
            f"DESCRIPTION:{_texto_ics(resumen)}",
            "TRIGGER:PT0M",
            "END:VALARM",
            "END:VEVENT",
        ]
    lineas.append("END:VCALENDAR")
    return "".join(_plegar_ics(linea) + "\r\n" for linea in lineas)


def escribir_recordatorio(carpeta: Path, plan: dict | None) -> Path | None:
    """Deja en la carpeta el recordatorio de la semana abierta y borra los de las demás."""
    destino = carpeta / plan["archivo"] if plan else None
    for viejo in carpeta.glob("recordatorio-s*.ics"):
        if viejo != destino:
            viejo.unlink()
    if not plan:
        return None
    texto = contenido_recordatorio(plan)
    if not destino.exists() or destino.read_bytes() != texto.encode("utf-8"):
        destino.write_bytes(texto.encode("utf-8"))
    return destino


def cobros_de_semana(semana: SemanaRender) -> dict[str, Decimal]:
    """Lo que cobra cada ganador de una semana oficial (cerrada y con partidos suficientes).

    Es la misma cuenta que publica cada semana en `premio`: con empate, cada
    ganador cobra el monto ya redondeado a centavos.
    """
    if semana.estado != "cerrada" or semana.tabla is None or semana.tabla.empty:
        return {}
    if semana.cerrados < UMBRAL_SEMANA:
        return {}
    primeros = ganadores(semana.tabla)
    cada_uno = premio_semanal(len(primeros))
    return {nombre: cada_uno for nombre in primeros}


def cobrado_en_centavos(semanas: list[SemanaRender], indice_global: dict[str, int]) -> list[int]:
    """Lo ya ganado en semanas oficiales por cada participante, en centavos."""
    total = [Decimal("0")] * len(indice_global)
    for semana in semanas:
        for nombre, monto in cobros_de_semana(semana).items():
            total[indice_global[nombre]] += monto
    return [int((monto * 100).to_integral_value()) for monto in total]


#: Medalla de cada lugar con premio. Del 4º en adelante no hay medalla: un
#: escalón del podio puede quedar en 7º si hay empates arriba, y ese no cobra.
MEDALLAS = {1: "oro", 2: "plata", 3: "bronce"}


def _armar_podio(general: list[dict], participantes: list[str], reparto: list[dict]) -> list[dict]:
    """Los tres primeros escalones de puntos, agrupando a los empatados.

    Al arrancar la temporada medio mundo va empatado, así que el podio se arma
    por posición y no por persona: un escalón puede llevar a veinte. El color
    sale del lugar y no del escalón: con cinco empatados en 2º, el escalón que
    sigue es el 7º y no lleva bronce. `reparto` es el de hoy: cuánto se llevaría
    cada quien si la temporada terminara ahora.
    """
    escalones: list[dict] = []
    for fila in general:
        actual = escalones[-1] if escalones else None
        if actual is None or actual["pos"] != fila["pos"]:
            if len(escalones) == 3:
                break
            escalones.append({"pos": fila["pos"], "total": fila["total"], "nombres": []})
            actual = escalones[-1]
        actual["nombres"].append(participantes[fila["p"]])

    premios = {fila["nombre"]: fila["premio"] for fila in reparto}
    for escalon in escalones:
        escalon["cuantos"] = len(escalon["nombres"])
        # Con muchos empatados se cuenta, no se enlista.
        escalon["enlistar"] = escalon["cuantos"] <= MAXIMO_NOMBRES_PODIO
        escalon["medalla"] = MEDALLAS.get(escalon["pos"], "sin-medalla")
        # Lo que se llevaría cada integrante del escalón (los empatados cobran igual).
        escalon["premio"] = premios.get(escalon["nombres"][0])
    return escalones


def _porciento(fraccion) -> str:
    """70%, 6%, 33.3%: sin decimales si es redondo."""
    valor = Decimal(fraccion) * 100
    if valor == valor.to_integral_value():
        return f"{valor:.0f}%"
    return f"{valor:.1f}%"


def _grupos_del_reparto(reparto: list[dict]) -> list[dict]:
    """El reparto agrupado por lugar: quiénes empatan y cuánto toca a cada uno."""
    grupos: list[dict] = []
    for fila in reparto:
        if not grupos or grupos[-1]["pos"] != fila["pos"]:
            grupos.append({"pos": fila["pos"], "p": [], "aciertos": fila["aciertos"],
                           "porcentaje": fila["porcentaje"], "premio": fila["premio"]})
        grupos[-1]["p"].append(fila["p"])
    return grupos


def _ejemplo_reparto(grupos: list[int]) -> list[tuple[int, int, str]]:
    """(lugar, cuántos, premio de cada uno) si los primeros lugares se agrupan así.

    Sale de `reparto_final` con una tabla inventada, para que los ejemplos de la
    dinámica nunca se desfasen de la regla que de verdad se aplica.
    """
    filas, lugar = [], 1
    for cuantos in grupos:
        filas += [{"participante": f"{lugar}-{i}", "posicion": lugar, "acumulado": 100 - lugar}
                  for i in range(cuantos)]
        lugar += cuantos
    salida: list[tuple[int, int, str]] = []
    for fila in reparto_final(pd.DataFrame(filas)):
        if not salida or salida[-1][0] != fila["posicion"]:
            salida.append((fila["posicion"], 0, _pesos(fila["premio"])))
        lugar_, cuantos_, premio = salida[-1]
        salida[-1] = (lugar_, cuantos_ + 1, premio)
    return salida


def dinamica() -> dict[str, list[str]]:
    """Cómo se gana, en palabras y con los montos de verdad."""
    montos = [_pesos(ACUMULADO_TOTAL * pct) for pct in REPARTO_FINAL]
    solo_y_cinco = _ejemplo_reparto([1, 5])
    tres_arriba = _ejemplo_reparto([3])
    dos_arriba = _ejemplo_reparto([2, 1])
    return {
        "semana": [
            f"Gana quien tenga más aciertos y se lleva {_pesos(PREMIO_SEMANAL)}. Si empatan, se divide entre ellos.",
            "Si un partido termina empatado, nadie acierta.",
        ],
        "temporada": [
            f"Cada semana se apartan {_pesos(ACUMULADO_SEMANAL)} para la bolsa final: "
            f"{_pesos(ACUMULADO_TOTAL)} al terminar las {SEMANAS_TEMPORADA} semanas.",
            f"Se buscan 3 ganadores, los 3 primeros lugares de la tabla general: el 1.º se lleva "
            f"{montos[0]}, el 2.º {montos[1]} y el 3.º {montos[2]}. Del 4.º lugar en adelante no hay premio.",
        ],
        "empates": [
            "Los premios de los lugares que ocupan los empatados se juntan y se dividen parejo entre ellos.",
            f"Si el 1.º va solo, es campeón y se lleva {solo_y_cinco[0][2]}. Si atrás hay 5 empatados en 2.º, "
            f"se juntan el 2.º y el 3.º y cada uno de los 5 se lleva {solo_y_cinco[1][2]}.",
            f"Si 3 empatan en 1.º, se juntan los tres premios y cada uno se lleva {tres_arriba[0][2]}.",
            f"Si 2 empatan en 1.º, se juntan el 1.º y el 2.º ({dos_arriba[0][2]} cada uno) y quien sigue "
            f"es 3.º con {dos_arriba[1][2]}.",
        ],
    }


def _pesos(cantidad) -> str:
    """Formato de dinero: $5,200 si es redondo, $1,733.33 si no."""
    cantidad = Decimal(cantidad)
    if cantidad == cantidad.to_integral_value():
        return f"${cantidad:,.0f}"
    return f"${cantidad:,.2f}"


def quien_va_primero(tabla_acumulada: pd.DataFrame) -> tuple[list[str], str, str]:
    """Los nombres de quien va arriba, su verbo y sus aciertos.

    Con tres o más empatados se cuentan: sus nombres ya no caben en una portada.
    """
    primeros = tabla_acumulada[tabla_acumulada["posicion"] == 1]
    if primeros.empty:
        return [], "", ""
    cuantos = len(primeros)
    aciertos = int(primeros.iloc[0]["acumulado"])
    return (
        list(primeros["participante"]) if cuantos <= 2 else [f"{cuantos} empatados"],
        "va" if cuantos == 1 else "van",
        f"con {aciertos} {'acierto' if aciertos == 1 else 'aciertos'}",
    )


def como_va_la_semana(numero: int, cerrados: int, total: int) -> tuple[str, str]:
    """El título de la semana y su avance, contando todos sus partidos y no solo los ya repartidos."""
    if total and cerrados >= total:
        return f"Semana {numero} cerrada", f"{total} partidos jugados"
    return f"Semana {numero}", f"{cerrados} de {total} partidos jugados"


def descripcion_de_portada(tabla_acumulada: pd.DataFrame, numero: int, cerrados: int, total: int) -> str:
    """El texto que acompaña a la portada al compartir el enlace: dice lo mismo que ella."""
    nombres, verbo, aciertos = quien_va_primero(tabla_acumulada)
    titulo, avance = como_va_la_semana(numero, cerrados, total)
    semana = f"{titulo}." if total and cerrados >= total else f"{titulo}: {avance}."
    if not nombres:
        return semana
    return f"{verbo.capitalize()} en primero {' y '.join(nombres)} {aciertos}. {semana}"


def _tipografia() -> str:
    """La fuente en base64, lista para meterse en un `src:` del CSS."""
    if not RUTA_TIPOGRAFIA.exists():
        _log.warning("No encontré %s; la página usará la fuente del sistema.", RUTA_TIPOGRAFIA)
        return ""
    return base64.b64encode(RUTA_TIPOGRAFIA.read_bytes()).decode("ascii")


def _abre_regex(salida: list[str]) -> bool:
    """Una diagonal abre una expresión regular después de un signo o de `return`; si no, divide."""
    antes = "".join(salida[-12:]).rstrip()
    return not antes or antes[-1] in "(,=:[!&|?{};>" or antes.endswith("return")


def _sin_comentarios_js(codigo: str) -> str:
    """Quita los comentarios de un script sin tocar textos ni expresiones regulares.

    Solo reconoce lo que usa el portal: comillas, comentarios y expresiones regulares.
    Lo demás pasa tal cual. Si el código no cierra, truena: `generar_html` publica con notas.
    """
    salida: list[str] = []
    i, largo = 0, len(codigo)
    while i < largo:
        letra = codigo[i]
        if letra in "\"'`":
            fin = i + 1
            while codigo[fin] != letra:
                fin += 2 if codigo[fin] == "\\" else 1
            salida.append(codigo[i : fin + 1])
            i = fin + 1
        elif codigo.startswith("//", i):
            fin = codigo.find("\n", i)
            i = largo if fin < 0 else fin
        elif codigo.startswith("/*", i):
            i = codigo.index("*/", i) + 2
        elif letra == "/" and _abre_regex(salida):
            fin, en_clase = i + 1, False
            while codigo[fin] != "/" or en_clase:
                if codigo[fin] == "\\":
                    fin += 1
                elif codigo[fin] in "[]":
                    en_clase = codigo[fin] == "["
                fin += 1
            salida.append(codigo[i : fin + 1])
            i = fin + 1
        else:
            salida.append(letra)
            i += 1
    return "".join(salida)


def _sin_renglones_vacios(texto: str) -> str:
    """Conserva la sangría: `_funcion` de las pruebas busca las funciones por ella."""
    return "\n".join(renglon.rstrip() for renglon in texto.splitlines() if renglon.strip())


def _sin_comentarios(html: str) -> str:
    """Lo publicado no lleva las notas internas del <style> ni las del script principal.

    La base64 de la fuente no puede traer `/*`, el JSON de los datos y la red de
    seguridad no se tocan, y el script principal es siempre el último de la página.
    """
    inicio, fin = html.index("<style>") + len("<style>"), html.index("</style>")
    css = _sin_renglones_vacios(re.sub(r"/\*.*?\*/", "", html[inicio:fin], flags=re.S))
    html = f"{html[:inicio]}\n{css}\n{html[fin:]}"
    inicio, fin = html.rindex("<script>") + len("<script>"), html.rindex("</script>")
    js = _sin_renglones_vacios(_sin_comentarios_js(html[inicio:fin]))
    return f"{html[:inicio]}\n{js}\n{html[fin:]}"


def _entorno() -> Environment:
    return Environment(
        loader=FileSystemLoader(DIR_PLANTILLAS),
        # La plantilla se llama index.html.j2: sin "j2" aquí, select_autoescape
        # la dejaba sin escapar y un nombre con código habría entrado tal cual.
        autoescape=select_autoescape(["html", "j2"]),
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
    )


def generar_sello_version(ruta_salida: Path, momento: datetime, firma: str) -> Path:
    """Escribe un archivo diminuto con la hora de generación y la firma.

    GitHub Pages sirve el HTML con `cache-control: max-age=600` y esa cabecera
    no se puede cambiar publicando por rama. O sea que un teléfono se queda
    hasta diez minutos con una copia vieja, justo en domingo. La página
    consulta este archivo —unos cien bytes, sin caché— y se recarga sola si la
    firma es otra. La hora le dice, además, que el cálculo sigue vivo.
    """
    ruta = Path(ruta_salida)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(
        json.dumps({"generado": momento.isoformat(), "version": VERSION, "firma": firma}, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return ruta


def _sello_publicado(ruta: Path) -> dict:
    try:
        return json.loads(Path(ruta).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def firma_publicada(dir_sitio: Path) -> str | None:
    """La firma de lo que ya está publicado en esa carpeta, si hay."""
    return _sello_publicado(Path(dir_sitio) / "version.json").get("firma")


#: Lo que cambia con cada jugada en un partido abierto. El navegador lo pide a
#: ESPN por su cuenta: no vale una publicación ni recargarle la página a nadie.
_PASAJERO = ("mv", "ml", "g", "vivo", "e")
_AVISOS = {ESTADOS[estado] for estado in ESTADOS_DE_AVISO}


def _sin_lo_pasajero(partido: dict) -> dict:
    if partido["cerrado"]:
        return partido
    fijo = {clave: valor for clave, valor in partido.items() if clave not in _PASAJERO}
    if partido["e"] in _AVISOS:
        fijo["e"] = partido["e"]
    return fijo


#: El código que dibuja la página: si cambia uno, hay algo nuevo que publicar aunque los datos sigan igual.
_DIBUJAN = ("render_html.py", "render_png.py", "marca.py", "anillos.py", "ocaso.py", "temporada.py")


def _firma(datos: dict) -> str:
    """Identifica lo que se publica: si no cambia, no hay nada nuevo que contar.

    Cubre los datos oficiales y el código que los dibuja, para que una versión
    nueva también se publique. Deja fuera la hora y los marcadores en curso.
    """
    fijos = {clave: valor for clave, valor in datos.items() if clave not in ("actualizado", "generado")}
    fijos["semanas"] = [
        {
            **semana,
            "partidos": [_sin_lo_pasajero(p) for p in semana["partidos"]],
            "por_entregar": [_sin_lo_pasajero(p) for p in semana["por_entregar"]],
            # Dentro de un empate las filas siguen a quien va ganando en este momento.
            "tabla": sorted(semana["tabla"], key=lambda fila: fila["p"]),
        }
        for semana in datos["semanas"]
    ]
    resumen = hashlib.sha256(json.dumps(fijos, ensure_ascii=False, sort_keys=True).encode("utf-8"))
    aqui = Path(__file__).resolve().parent
    for ruta in (*sorted(DIR_PLANTILLAS.glob("*.j2")), *(aqui / n for n in _DIBUJAN)):
        resumen.update(ruta.read_bytes())
    return resumen.hexdigest()[:16]


def _toca_latido(semanas: list[SemanaRender], sello: dict, momento: datetime) -> bool:
    """Hay un partido en curso y ya pasó un rato desde el último sello."""
    if not any(p.en_curso(momento) for s in semanas for p in (*s.partidos, *s.faltantes)):
        return False
    try:
        anterior = datetime.fromisoformat(sello["generado"])
    except (KeyError, TypeError, ValueError):
        return True
    return momento - anterior >= timedelta(minutes=MINUTOS_LATIDO)


def generar_pagina_de_carga(ruta_salida: Path, url_funcion: str = URL_FUNCION) -> Path:
    """Escribe la página del enlace personal para cargar la semana.

    No sale en ningún menú: la abre solo quien tiene su enlace, que trae la
    llave después del "#". Sin una llave válida la página no deja hacer nada, y
    lo único a lo que se puede conectar es la función que recibe los archivos.
    """
    partes = urlsplit(url_funcion)
    html = _entorno().get_template("cargar.html.j2").render(
        marca=MARCA,
        desarrollador=DESARROLLADOR,
        etapa=ETAPA,
        version=VERSION,
        tema_campo=tema_campo(),
        marca_svg=marca.svg(),
        marca_palabra=marca.palabra(),
        favicon=marca.favicon(),
        origen_funcion=f"{partes.scheme}://{partes.netloc}",
        config={"funcion": url_funcion, "portal": "./", "maximo": TAMANO_MAXIMO},
    )
    ruta = Path(ruta_salida)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(html, encoding="utf-8")
    return ruta


def generar_prueba_de_red(ruta_salida: Path, url_funcion: str = URL_FUNCION) -> Path:
    """Escribe una página que prueba, desde el teléfono de quien la abra, cada
    conexión que usan el portal y la página del enlace.

    Sirve para lo que no se puede reproducir desde aquí: una red celular, un
    teléfono viejo, un nodo del CDN distinto. Con una captura basta.
    """
    partes, espn = urlsplit(url_funcion), urlsplit(URL_SCOREBOARD)
    html = _entorno().get_template("red.html.j2").render(
        marca=MARCA,
        version=VERSION,
        url_funcion=url_funcion,
        url_espn=URL_SCOREBOARD,
        caja=CAJA_COPIA,
        tema_campo=tema_campo(),
        marca_svg=marca.svg(),
        marca_palabra=marca.palabra(),
        favicon=marca.favicon(),
        origen_funcion=f"{partes.scheme}://{partes.netloc}",
        origen_espn=f"{espn.scheme}://{espn.netloc}",
    )
    ruta = Path(ruta_salida)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(html, encoding="utf-8")
    return ruta


def generar_trabajador(ruta_salida: Path) -> Path:
    """Escribe sw.js, el que guarda en el teléfono la última página completa del portal.

    Con datos celulares la página a veces no llega o llega cortada: así, quien ya la abrió una
    vez la vuelve a abrir aunque la red falle, con aviso de que es lo guardado.
    """
    tema = tema_campo()
    texto = _entorno().get_template("sw.js.j2").render(
        trabajador=TRABAJADOR,
        caja=CAJA_COPIA,
        espera=ESPERA_COPIA_MS,
        marca=MARCA,
        fondo=tema["--bg"],
        letra=tema["--txt"],
        tenue=tema["--tenue"],
        acento=tema["--acento"],
    )
    ruta = Path(ruta_salida)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(texto, encoding="utf-8")
    return ruta


def generar_manifiesto(ruta_salida: Path, marca: str = MARCA) -> Path:
    """Escribe el manifiesto que usan iOS y Android al guardar el sitio."""
    contenido = {
        "id": "/angabave/",
        "name": f"{marca} · Quiniela NFL",
        "short_name": marca,
        "description": "Tabla general, ganadores por semana, premios, marcador en vivo y los picks de todos.",
        "categories": ["sports"],
        "start_url": ".",
        "scope": ".",
        "display": "standalone",
        "orientation": "portrait",
        "background_color": BASE_CAMPO["bg"].lower(),
        "theme_color": BASE_CAMPO["bg"].lower(),
        "lang": "es-MX",
        "icons": [
            {"src": "icono-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "icono-512.png", "sizes": "512x512", "type": "image/png"},
            {"src": "icono-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        ],
        # Solo Android: mantener presionado el ícono muestra estos accesos.
        "shortcuts": [
            {"name": nombre, "url": url, "icons": [{"src": "icono-192.png", "sizes": "192x192", "type": "image/png"}]}
            for nombre, url in (
                ("Armar mis picks", "./#picks"),
                ("Hoy", "./#hoy"),
                ("Semana en curso", "./#semana"),
                ("Tabla general", "./#general"),
            )
        ],
    }
    ruta = Path(ruta_salida)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(contenido, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return ruta


def generar_html(
    *,
    anio: int,
    semanas: list[SemanaRender],
    tabla_acumulada: pd.DataFrame,
    posiciones_previas: dict[str, int] | None = None,
    ruta_salida: Path = RUTA_SALIDA,
    momento: datetime | None = None,
    desarrollador: str = DESARROLLADOR,
) -> Path:
    """Escribe la página de la temporada y devuelve la ruta.

    Si no hay novedad la deja como está: una publicación sin nada nuevo le
    recargaba la página a todos y dejaba un commit vacío cada dos minutos.
    """
    momento = momento or ahora_cdmx()
    semanas = sorted(semanas, key=lambda semana: semana.numero)

    participantes = list(tabla_acumulada["participante"])
    for semana in semanas:
        for nombre in semana.picks:
            if nombre not in participantes:
                participantes.append(nombre)
    indice_global = {nombre: indice for indice, nombre in enumerate(participantes)}

    columnas_semana = [c for c in tabla_acumulada.columns if c.startswith("S") and c[1:].isdigit()]
    previas = posiciones_previas or {}
    general = []
    for fila in tabla_acumulada.to_dict("records"):
        nombre_fila = fila["participante"]
        antes = previas.get(nombre_fila)
        general.append(
            {
                "p": indice_global[nombre_fila],
                "pos": int(fila["posicion"]),
                "total": int(fila["acumulado"]),
                "err": int(fila["errores"]),
                # Cuánto subió o bajó desde la semana pasada. Positivo = subió.
                "mov": (antes - int(fila["posicion"])) if antes is not None else None,
                "sem": {columna[1:]: int(fila[columna]) for columna in columnas_semana},
            }
        )

    activa = next(
        (s for s in reversed(semanas) if s.estado == "en_vivo"),
        next((s for s in reversed(semanas) if s.estado == "pendiente"), semanas[-1] if semanas else None),
    )

    jugadas = [semana for semana in semanas if semana.picks]
    cerrados_temporada = sum(semana.cerrados for semana in jugadas)
    podio_listo = cerrados_temporada >= UMBRAL_PODIO
    hay_juego = any(semana.pendientes for semana in semanas)

    temporada_cerrada = (
        len(jugadas) >= SEMANAS_TEMPORADA
        and all(semana.estado == "cerrada" for semana in jugadas)
    )
    recta_final = es_recta_final(semanas, anio, momento)
    # Cómo quedaría la bolsa final si la temporada terminara hoy. Al cerrar las
    # 18 semanas, ese mismo cálculo es el reparto oficial.
    del_final = reparto_final(tabla_acumulada)
    reparto_hoy = [
        {
            "pos": fila["posicion"],
            "p": indice_global[fila["participante"]],
            "nombre": fila["participante"],
            "aciertos": fila["aciertos"],
            "porcentaje": _porciento(fila["porcentaje"]),
            "premio": _pesos(fila["premio"]),
        }
        for fila in del_final
    ]
    reparto = reparto_hoy if temporada_cerrada else []

    cobrado = cobrado_en_centavos(semanas, indice_global)
    premios = {
        "semanal": _pesos(PREMIO_SEMANAL),
        # Lo que cobra cada ganador según cuántos ganen: el navegador solo lo lee.
        "semanal_por_ganadores": {
            str(n): _pesos(premio_semanal(n)) for n in range(1, max(len(indice_global), 1) + 1)
        },
        "acumulado_semanal": _pesos(ACUMULADO_SEMANAL),
        "total": _pesos(ACUMULADO_TOTAL),
        "semanas_temporada": SEMANAS_TEMPORADA,
        "semanas_jugadas": len(jugadas),
        "apartado": _pesos(ACUMULADO_SEMANAL * len(jugadas)),
        "reparto": reparto,
        "temporada_cerrada": temporada_cerrada,
        # Los grupos que hoy se llevarían algo de la bolsa final, con su parte.
        "hoy": _grupos_del_reparto(reparto_hoy),
        # Lo que cada quien ya ganó en semanas oficiales, por índice de participante.
        # Los textos salen de aquí para que el navegador no divida centavos.
        "cobrado": cobrado,
        "cobrado_texto": [_pesos(Decimal(c) / 100) if c else "" for c in cobrado],
        "reglas": [
            {"lugar": f"{i}.º", "porcentaje": _porciento(pct), "monto": _pesos(ACUMULADO_TOTAL * pct)}
            for i, pct in enumerate(REPARTO_FINAL, start=1)
        ],
        "dinamica": dinamica(),
    }

    bloques = [_datos_semana(semana, indice_global) for semana in semanas]
    de_la_temporada = temporada.resumen(
        general=general,
        bloques=bloques,
        cobrado=cobrado,
        finales={indice_global[f["participante"]]: int((f["premio"] * 100).to_integral_value()) for f in del_final},
        pesos=lambda centavos: _pesos(Decimal(centavos) / 100),
    )
    plan_recordatorio = _plan_recordatorio(bloques, activa.numero if activa else None, momento)

    datos = {
        "marca": MARCA,
        "anio": anio,
        "actualizado": _fecha_larga(momento),
        # En ISO para que el navegador pueda medir cuánto lleva sin refrescarse.
        "generado": momento.isoformat(),
        "rezago": MINUTOS_REZAGO,
        "logo": marca.para_canvas(),
        # El fondo del tema sin equipo, para la barra del navegador.
        "fondo": (BASE_OCASO if recta_final else BASE_CAMPO)["bg"].lower(),
        "participantes": participantes,
        "colores": paleta_equipos(),
        "siglas": _siglas(),
        "temas": temas_equipos(recta_final),
        "general": general,
        "semanas": bloques,
        "activa": activa.numero if activa else None,
        "premios": premios,
        # Lo que hizo cada quien, los reconocimientos y qué anillo le toca (temporada.py).
        "temporada": de_la_temporada,
        "podio_listo": podio_listo,
        "cerrados_temporada": cerrados_temporada,
        "umbral_podio": UMBRAL_PODIO,
        "correo": CORREO_ORGANIZADOR,
        # El archivo del cierre para el calendario, si esta semana lo hay.
        "recordatorio": plan_recordatorio,
        # Acción de Gracias, navidad y la recta final: cuándo se viste el portal y qué semanas llevan su boleta.
        "fiestas": _fiestas(semanas, anio, recta_final),
        # Los focos de navidad de cada equipo, para la serie de quien eligió el suyo.
        "focos": {} if recta_final else FOCOS_EQUIPO,
        # Capa en vivo: el navegador consulta ESPN directo. Solo refresca el
        # marcador de partidos que aquí siguen abiertos; jamás cierra uno ni
        # toca el conteo oficial, que se calcula en CI y ya está probado.
        "vivo": {
            "url": URL_SCOREBOARD,
            "cada": SEGUNDOS_VIVO,
            "equipos": ABREVIATURAS_ESPN,
            # ESPN describe el estado en inglés: se traduce también en el
            # navegador, no solo en el lado de Python.
            "estados": ESTADOS,
        } if hay_juego else None,
    }
    firma = _firma(datos)
    datos["firma"] = firma

    ruta_salida = Path(ruta_salida)
    ruta_salida.parent.mkdir(parents=True, exist_ok=True)
    # Estas no llevan hora: si no cambiaron, no dejan nada que publicar.
    generar_manifiesto(ruta_salida.parent / "manifest.webmanifest")
    generar_pagina_de_carga(ruta_salida.parent / "cargar.html")
    generar_prueba_de_red(ruta_salida.parent / "red.html")
    generar_trabajador(ruta_salida.parent / "sw.js")
    escribir_recordatorio(ruta_salida.parent, plan_recordatorio)

    ruta_sello = ruta_salida.parent / "version.json"
    sello = _sello_publicado(ruta_sello)
    if sello.get("firma") == firma and ruta_salida.exists():
        if _toca_latido(semanas, sello, momento):
            generar_sello_version(ruta_sello, momento, firma)
        _log.info("Sin novedad: %s se queda como está.", ruta_salida.name)
        return ruta_salida

    podio = _armar_podio(general, participantes, reparto_hoy) if podio_listo else []
    # Qué lugares cobrarían hoy y tras qué fila cae la raya de la tabla general.
    cobran = {g["pos"]: MEDALLAS.get(g["pos"], "") for g in premios["hoy"]} if podio_listo else {}
    corte_tras = max((i for i, fila in enumerate(general) if fila["pos"] in cobran), default=-1)
    contexto = {
        "marca_svg": marca.svg(),
        "marca_palabra": marca.palabra(),
        "tema_campo": tema_ocaso() if recta_final else tema_campo(),
        "recta_final": recta_final,
        "cielo": ocaso.cielo() if recta_final else "",
        # Los anillos solo viajan cuando ya hay temporada que contar. Mientras falten partidos dicen «HASTA AHORA».
        "anillos": anillos.anillos(anio, temporada_cerrada) if de_la_temporada else {},
        "tipografia": _tipografia(),
        "campo_html": campo.html(),
        "campo_css": campo.css(),
        "campo_datos": campo.datos_pagina(),
        "favicon": marca.favicon(),
        "marca": MARCA,
        "etapa": ETAPA,
        "version": VERSION,
        "trabajador": TRABAJADOR,
        "sitio": SITIO,
        "firma": firma,
        "tamano_portada": TAMANO_PORTADA,
        # La semana de la portada es la última con picks, igual que en cli.py.
        "descripcion": (
            descripcion_de_portada(tabla_acumulada, jugadas[-1].numero, jugadas[-1].cerrados, jugadas[-1].total)
            if jugadas else "Tabla general, ganadores por semana y marcador en vivo."
        ),
        "anio": anio,
        "desarrollador": desarrollador,
        "actualizado": _fecha_larga(momento),
        "podio_listo": podio_listo,
        "cerrados_temporada": cerrados_temporada,
        "umbral_podio": UMBRAL_PODIO,
        "premios": premios,
        # El \u003c evita que un "<" del contenido cierre el <script> por accidente.
        "datos": json.dumps(datos, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c"),
        "general": general,
        "podio": podio,
        "cobran": cobran,
        "corte_tras": corte_tras,
        "lider": general[0] if general else None,
        "empates_arriba": [participantes[f["p"]] for f in general if f["pos"] == 1],
        "participantes": participantes,
        "semanas": semanas,
        "activa": activa,
        "columnas_semana": columnas_semana,
    }

    html = _entorno().get_template("index.html.j2").render(**contexto)
    try:
        html = _sin_comentarios(html)
    except (ValueError, IndexError):
        # Quitar las notas es un ahorro: si algo raro lo impide, la página sale con ellas.
        _log.warning("No pude quitar los comentarios de la página; se publica con ellos.")
    ruta_salida.write_text(html, encoding="utf-8")
    generar_sello_version(ruta_sello, momento, firma)
    _log.info("Escribí %s (%.0f KB).", ruta_salida, len(html.encode("utf-8")) / 1024)
    return ruta_salida
