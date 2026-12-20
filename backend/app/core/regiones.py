from __future__ import annotations

from typing import NamedTuple


class Region(NamedTuple):
    codigo: int
    nombre: str


REGIONES: list[Region] = [
    Region(15, "Arica y Parinacota"),
    Region(1, "Tarapacá"),
    Region(2, "Antofagasta"),
    Region(3, "Atacama"),
    Region(4, "Coquimbo"),
    Region(5, "Valparaíso"),
    Region(13, "Metropolitana de Santiago"),
    Region(6, "Libertador General Bernardo O'Higgins"),
    Region(7, "Maule"),
    Region(16, "Ñuble"),
    Region(8, "Biobío"),
    Region(9, "La Araucanía"),
    Region(14, "Los Ríos"),
    Region(10, "Los Lagos"),
    Region(11, "Aysén del General Carlos Ibáñez del Campo"),
    Region(12, "Magallanes y de la Antártica Chilena"),
]

CODIGOS_REGION = [r.codigo for r in REGIONES]
