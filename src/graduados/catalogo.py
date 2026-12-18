"""Catálogo de cuadros: lee todos los libros extraídos y clasifica cada cuadro.

La numeración de los cuadros cambia entre ediciones, por eso la clasificación se
hace por regex sobre el título. El sector y el nivel salen del nombre del archivo
(los títulos de los libros de gestión privada a veces dicen "2.1.x" por error).
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path

from .config import DIR_EXTRAIDO
from .lector import Cuadro, leer_libro


@dataclass
class CuadroCatalogado:
    edicion: int
    archivo: str
    capitulo: str        # "2" (pregrado y grado), "3" (posgrado), "1.1", "1.2", ...
    sector: str | None   # "estatal" | "privado" | "extranjero" | "internacional" | None
    tipo: str | None     # clasificación del contenido (ver TIPOS)
    cuadro: Cuadro


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r"(\w+)as/os\b", r"\1os", s)   # egresadas/os, nuevas/os -> egresados, nuevos
    s = re.sub(r"(\w+)os/as\b", r"\1os", s)   # egresados/as -> egresados
    s = re.sub(r"\(\d+\)", " ", s)             # llamadas a notas: "estudio(1)"
    s = s.replace("detitulos", "de titulos").replace("discplina", "disciplina").replace("cienciasde", "ciencias de")
    return re.sub(r"\s+", " ", s).strip()


def capitulo_y_sector(archivo: str) -> tuple[str, str | None]:
    a = _norm(archivo)
    if "posgrado" in a:
        cap = "3"
    elif "pregrado" in a or "pregado" in a:
        cap = "2"
    elif re.search(r"\b1\.?1\b|datos generales", a):
        cap = "1.1"
    elif re.search(r"\b1\.?2\b|indicadores", a):
        cap = "1.2"
    elif "rhun" in a or "rrhh" in a:
        cap = "4"
    elif "presupuesto" in a:
        cap = "5"
    else:
        cap = "6"
    sector = "estatal" if "estatal" in a else ("privado" if "privad" in a else None)
    return cap, sector


# (tipo, regex sobre el título normalizado). Se evalúan en orden; gana el primero.
TIPOS_GRADO = [
    ("serie", r"^-?\s*egresados de titulos de pregrado y grado y tasa"),
    ("pregrado", r"^-?\s*egresados de (titulos|ofertas) de pregrado\b(?! y grado)"),
    ("genero", r"egresados de titulos de pregrado y grado por genero"),
    ("edad", r"^-?\s*egresados de titulos de pregrado y grado por grupos? de edad"),
    ("rama", r"egresados de titulos de pregrado y grado por rama de estudio segun institucion"),
    ("disciplina", r"egresados de titulos de pregrado y grado por (disciplina|rama ciencias|rama\. rama de estudios)"),
    ("region_rama", r"^-?\s*egresados de titulos de pregrado y grado por region"),
    ("modalidad", r"egresados de (titulos de )?pregrado y grado por modalidad"),
    ("instruccion_madre", r"^-?\s*egresados de titulos de pregrado y grado segun nivel de instruccion de (la )?madre"),
    ("instruccion_padre", r"^-?\s*egresados de titulos de pregrado y grado segun nivel de instruccion de(l)? padre"),
    ("clima_educativo", r"^-?\s*egresados de titulos de pregrado y grado segun clima educativo"),
]
TIPOS_POSGRADO = [
    ("serie", r"^-?\s*(estudiantes, nuevos inscriptos y )?egresados de titulos de posgrado\. instituciones"),
    ("tipo_titulo", r"^-?\s*egresados de titulos de posgrados? por tipo de titulo\. instituciones"),
    ("rama_disciplina", r"egresados de titulos de posgrado segun rama"),
    ("region_rama", r"^-?\s*egresados de titulos de posgrado por tipo de titulo segun region"),
    ("modalidad", r"egresados de (titulos de )?posgrado por modalidad"),
]


def clasificar(capitulo: str, titulo: str, numero: str = "") -> str | None:
    t = _norm(titulo)
    reglas = TIPOS_GRADO if capitulo == "2" else TIPOS_POSGRADO if capitulo == "3" else []
    for tipo, rx in reglas:
        if re.search(rx, t):
            return tipo
    # 2016: el título del cuadro "sin rama" (2.1.14a) quedó truncado.
    if capitulo == "2" and re.fullmatch(r"2\.[12]\.14\.?a", numero) and t.endswith("egresados de titulos de pregrado y grado"):
        return "disciplina"
    return None


def sector_de_titulo(titulo: str, sector_archivo: str | None) -> str | None:
    t = _norm(titulo)
    if "gestion extranjera" in t:
        return "extranjero"
    if "gestion internacional" in t:
        return "internacional"
    return sector_archivo


def construir_catalogo(dir_extraido: Path = DIR_EXTRAIDO, capitulos=("2", "3"), ediciones=None) -> list[CuadroCatalogado]:
    out: list[CuadroCatalogado] = []
    for d in sorted(p for p in dir_extraido.iterdir() if p.is_dir()):
        ed = int(d.name)
        if ediciones and ed not in ediciones:
            continue
        for f in sorted(d.iterdir()):
            cap, sector = capitulo_y_sector(f.name)
            if cap not in capitulos:
                continue
            for c in leer_libro(f):
                out.append(CuadroCatalogado(
                    edicion=ed, archivo=f.name, capitulo=cap,
                    sector=sector_de_titulo(c.titulo, sector),
                    tipo=clasificar(cap, c.titulo, c.numero), cuadro=c,
                ))
    return out
