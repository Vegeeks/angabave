"""El cielo de la recta final: un atardecer detrás del estadio.

El sol está a la altura de lo que falta de la temporada: baja con cada partido que se juega y
con el último se mete. El campo es el de siempre (campo.py) con otra luz; aquí solo se dibuja
lo que queda detrás: el cielo con sus nubes, el sol, las tribunas a contraluz, las dos torres
prendiéndose y una parvada. Todo son formas planas en SVG y CSS, sin imágenes.
"""

from __future__ import annotations

from functools import lru_cache

__all__ = ["cielo"]


def _torre(clase: str, focos_prendidos: int) -> str:
    """Una torre de luz a contraluz: el poste, la parrilla y sus focos."""
    columnas, filas, paso = 6, 3, 4.6
    focos = []
    for i in range(columnas * filas):
        x = 20 + (i % columnas - (columnas - 1) / 2) * paso
        y = 9 + (i // columnas - (filas - 1) / 2) * paso
        focos.append(f'<circle class="{"on" if (i * 7) % (columnas * filas) < focos_prendidos else "off"}" cx="{x:.1f}" cy="{y:.1f}" r="1.6"/>')
    return (f'<svg class="torre {clase}" viewBox="0 0 40 70" aria-hidden="true" focusable="false">'
            '<path class="torre-hierro" d="M18.6 14H21.4L22.6 70H17.4ZM4.5 1.5H35.5V16.5H4.5Z"/>'
            f'<g class="torre-focos">{"".join(focos)}</g></svg>')


def _tribunas() -> str:
    """Las dos tribunas a contraluz, con el hueco por donde se mete el sol y unos celulares prendidos."""
    # El hueco queda en 62.5% del ancho, donde va el sol en teléfono y en compu.
    silueta = ("M0 6L90 11L210 19L330 28L430 37L505 45L560 50H690L742 45L800 36L880 25L950 15L1000 8V100H0Z")
    luces = []
    for i in range(46):
        x = (i * 173 + 31) % 1000
        # La orilla de arriba de la tribuna en ese punto, a ojo de la silueta.
        orilla = 6 + 44 * min(1, x / 540) if x < 620 else 50 - 42 * min(1, (x - 690) / 310 if x > 690 else 0)
        y = orilla + 5 + (i * 29) % 34
        luces.append(f'<circle cx="{x}" cy="{y:.0f}" r="1.1" opacity="{0.35 + (i * 13 % 7) / 11:.2f}"/>')
    return ('<svg class="tribunas" viewBox="0 0 1000 100" preserveAspectRatio="none" aria-hidden="true" focusable="false">'
            f'<path d="{silueta}"/></svg>'
            '<svg class="publico" viewBox="0 0 1000 100" preserveAspectRatio="xMidYMin slice" aria-hidden="true" focusable="false">'
            f'<g fill="#FFE3B0">{"".join(luces)}</g></svg>')


def _nubes() -> str:
    """Nubes largas y bajas, prendidas por abajo."""
    tiras = ((60, 20, 120, 3.4, .5), (148, 31, 86, 2.6, .55), (236, 14, 96, 2.2, .4), (318, 25, 110, 3, .5),
             (20, 40, 84, 2.4, .5), (352, 40, 74, 2.2, .55), (196, 44, 60, 1.8, .6))
    d = []
    for x, y, largo, alto, alfa in tiras:
        m = largo / 2
        d.append(f'<path opacity="{alfa}" d="M{x - m:g} {y}Q{x - m * .3:g} {y - alto * 1.5:g} {x + m * .1:g} {y - alto * .7:g}'
                 f'T{x + m:g} {y}Q{x:g} {y + alto:g} {x - m:g} {y}Z"/>')
    return ('<svg class="nubes" viewBox="0 0 390 60" preserveAspectRatio="xMidYMin slice" aria-hidden="true" focusable="false">'
            + "".join(d) + "</svg>")


def _parvada() -> str:
    """Seis pájaros en V que cruzan el cielo muy de vez en cuando."""
    aves = []
    for i, (x, y) in enumerate(((34, 10), (27, 6.5), (26, 14), (19, 3), (18, 18), (10, 0.5))):
        aves.append(f'<path style="--i:{i}" d="M{x} {y + 1.6}q2.4-3 4.6 0q2.2-3 4.6 0"/>')
    return f'<svg class="parvada" viewBox="0 -2 46 24" aria-hidden="true" focusable="false">{"".join(aves)}</svg>'


@lru_cache(maxsize=1)
def cielo() -> str:
    """Lo que va al fondo de .cancha en la recta final."""
    # El polvo que flota a contraluz: repartido con una cuenta fija, para que se vea igual cada vez.
    polvo = "".join(
        f'<i style="left:{(k * 37 + 11) % 100}%;--y:{18 + (k * 53) % 78}%;--s:{2 + k * 7 % 4}px;--d:{11 + k * 5 % 9}s;--t:-{k * 3.7 % 13:.1f}s"></i>'
        for k in range(16)
    )
    return ('<div class="cielo"><i class="cielo-tarde"></i><i class="sol-halo"></i><i class="sol"></i>'
            + _nubes() + _parvada() + _torre("una", 11) + _torre("otra", 7) + _tribunas()
            + '</div>' + f'<div class="polvo">{polvo}</div>')
