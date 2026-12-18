"""Tabla maestra de instituciones.

El anuario identifica a las instituciones sólo por un nombre corto, que cambia entre
ediciones. Acá se canoniza la etiqueta (alias editables en referencias/) y se asigna
un id estable: <SECTOR>-<slug del nombre canónico>.
"""
from __future__ import annotations

import re
import unicodedata

import pandas as pd

from .config import RAIZ

DIR_REF = RAIZ / "referencias"
PREFIJO = {"estatal": "EST", "privado": "PRI", "extranjero": "EXT", "internacional": "INT"}


def slug(s: str) -> str:
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def cargar_alias() -> dict[tuple[str, str], str]:
    a = pd.read_csv(DIR_REF / "instituciones_alias.csv", dtype=str)
    # La clave es el slug: absorbe diferencias de tildes, puntos, mayúsculas y espacios.
    return {(r.sector, slug(r.etiqueta_publicada)): r.nombre_canonico.strip() for r in a.itertuples()}


def canonizar(df: pd.DataFrame) -> pd.DataFrame:
    """Agrega nombre_canonico e institucion_id a las filas que son instituciones."""
    alias = cargar_alias()
    df = df.copy()
    es_inst = ~df.es_total & ~(df.nivel.eq("posgrado") & df.tipo.isin(["rama_disciplina", "region_rama"]))
    nombres = [alias.get((s, slug(e)), e) if ok else None for s, e, ok in zip(df.sector, df.etiqueta, es_inst)]
    df["nombre_canonico"] = nombres
    df["institucion_id"] = [f"{PREFIJO.get(s, 'XXX')}-{slug(n)}" if n else None for s, n in zip(df.sector, nombres)]
    return df


def construir_maestra(df: pd.DataFrame) -> pd.DataFrame:
    """Una fila por institución, con el grupo institucional de la edición más reciente."""
    inst = df[df.institucion_id.notna()]
    ultimo = (inst.dropna(subset=["grupo_institucion"])
              .sort_values(["edicion", "anio"])
              .groupby("institucion_id").grupo_institucion.last())
    con_dato = inst[inst.estado.isin(["ok", "calculado"]) & inst.medida.eq("egresados")]
    g = inst.groupby("institucion_id")
    m = pd.DataFrame({
        "sector": g.sector.first(),
        "nombre": g.nombre_canonico.first(),
        "grupo_institucion": ultimo,
        "etiquetas_publicadas": g.etiqueta.agg(lambda x: " | ".join(sorted(set(x)))),
        "primera_edicion": g.edicion.min(),
        "ultima_edicion": g.edicion.max(),
        "niveles": g.nivel.agg(lambda x: ",".join(sorted(set(x)))),
    })
    rango = con_dato.groupby("institucion_id").anio.agg(["min", "max"]).rename(
        columns={"min": "primer_anio_con_dato", "max": "ultimo_anio_con_dato"})
    m = m.join(rango)
    ev = pd.read_csv(DIR_REF / "instituciones_eventos.csv", dtype=str)
    ev["institucion_id"] = [f"{PREFIJO[s]}-{slug(n)}" for s, n in zip(ev.sector, ev.nombre_canonico)]
    ev["relacionada_id"] = [f"{PREFIJO[s]}-{slug(n)}" for s, n in zip(ev.relacionada_sector, ev.relacionada_nombre)]
    notas = ev.groupby("institucion_id").apply(
        lambda x: "; ".join(f"{a.evento} {a.anio} -> {a.relacionada_id}" for a in x.itertuples()), include_groups=False)
    m["eventos"] = notas
    return m.reset_index().sort_values(["sector", "grupo_institucion", "nombre"], na_position="last")
