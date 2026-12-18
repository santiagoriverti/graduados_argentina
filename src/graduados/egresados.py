"""Normalización de los cuadros catalogados a una tabla larga de egresados.

Esquema de salida (una fila por celda publicada):

    edicion, anio, nivel, sector, tipo, cuadro, hoja,
    etiqueta, es_total, grupo_institucion,
    medida, dim_1, cat_1, dim_2, cat_2, dim_3, cat_3,
    valor, estado

- nivel: "pregrado_grado" (pregrado + grado, como lo publica el anuario), "pregrado"
  (sólo títulos de pregrado, subconjunto del anterior; desde 2017), "posgrado"
- medida: egresados | estudiantes | nuevos_inscriptos | reinscriptos | proporcion
- dim_k / cat_k: dimensiones del cuadro (genero, edad, rama, disciplina, region,
  modalidad, tipo_titulo, nivel_educativo_madre, ...). En los cuadros de posgrado por
  rama/disciplina o región, la fila no es una institución sino la categoría.
"""
from __future__ import annotations

import re

import numpy as np
import pandas as pd

from .catalogo import CuadroCatalogado, _norm
from .config import CUADROS_DESCARTADOS

COLUMNAS = ["edicion", "anio", "nivel", "sector", "tipo", "cuadro", "hoja", "etiqueta", "es_total",
            "grupo_institucion", "medida", "dim_1", "cat_1", "dim_2", "cat_2", "dim_3", "cat_3",
            "valor", "estado"]

RAMAS = {
    "ciencias aplicadas": "Ciencias Aplicadas",
    "ciencias basicas": "Ciencias Básicas",
    "ciencias de la salud": "Ciencias de la Salud",
    "ciencias humanas": "Ciencias Humanas",
    "ciencias sociales": "Ciencias Sociales",
    "sin rama": "Sin Rama",
}
TIPOS_TITULO = {"doctorado": "Doctorado", "maestria": "Maestría", "especializacion": "Especialización",
                "especialidad": "Especialización", "total": "Total"}
GENERICOS = re.compile(
    r"^(anos?|region( cpres)?|rama( de estudios?)?|disciplinas?|tipo de titulo|grupos de edad|"
    r"nivel de instruccion.*|clima educativo del hogar|rama y disciplina|instituciones?|"
    r"egresados( de posgrado)?|modalidad( de estudio)?)$")


# ---------------------------------------------------------------- utilidades de texto

def medida_de(parte: str) -> str | None:
    p = _norm(parte).replace("%", "").strip()
    if re.match(r"^(est|estudiantes)\b", p):
        return "estudiantes"
    if p == "ni" or re.match(r"^(total )?nuev\w* insc", p):
        return "nuevos_inscriptos"
    if p in ("re", "r", "ri") or p.startswith("reinsc"):
        return "reinscriptos"
    if p in ("egr", "egre") or re.match(r"^egres\w*|^egresd\w*", p):
        return "egresados"
    return None


def es_anio(parte: str) -> bool:
    return bool(re.fullmatch(r"(19|20)\d{2}", parte.strip()))


def rama_canonica(s: str) -> str | None:
    t = _norm(s)
    t = re.sub(r"^total( de)? ", "", t)
    return RAMAS.get(t)


RE_SUBTOTAL_SIN_TOTAL = re.compile(
    r"^(universidad(es)?|institutos? universitarios?|instituciones( universitarias)?)"
    r"( de gestion)?( (nacionales|estatales|privad[oa]s|provinciales|extranjer[oa]s|internacionales))?$")


def es_total(s: str) -> bool:
    n = _norm(s)
    return n.startswith("total") or bool(RE_SUBTOTAL_SIN_TOTAL.match(n))


def region_canonica(s: str) -> str:
    t = re.sub(r"^(Total\s+)?(Región|Region)\s+", "", s.strip(), flags=re.I).strip()
    return t


def anio_de_titulo(titulo: str) -> int | None:
    t = _norm(titulo)
    m = re.findall(r"\bano (\d{4})\b", t)
    return int(m[-1]) if m else None


def rama_de_titulo(titulo: str) -> str | None:
    t = _norm(titulo)
    m = re.search(r"rama(?: de estudios?)?\.?\s+(ciencias ?de la salud|ciencias [a-z]+|sin rama)", t)
    if m:
        return RAMAS.get(m.group(1).replace("ciencias de la", "ciencias de la"))
    return None


def grupo_de_total(etiqueta: str, sector: str | None = None) -> str | None:
    t = _norm(etiqueta)
    if RE_SUBTOTAL_SIN_TOTAL.match(t):  # 2018: "Universidades Privadas" sin la palabra Total
        t = "total " + t
    if not t.startswith("total"):
        return None
    if t == "total institutos universitarios":  # sin calificar: depende del libro
        return "Institutos Universitarios Privados" if sector == "privado" else "Institutos Universitarios Nacionales"
    if t == "total universidades":
        return "Universidades Privadas" if sector == "privado" else "Universidades Nacionales"
    if re.search(r"institutos? universitarios? (nacionales|estatales)", t):
        return "Institutos Universitarios Nacionales"
    if re.search(r"universidades? (nacionales|estatales)", t):
        return "Universidades Nacionales"
    if re.search(r"institutos? universitarios? provinciales", t):
        return "Institutos Universitarios Provinciales"
    if re.search(r"universidad(es)? provincial", t):
        return "Universidades Provinciales"
    if re.search(r"institutos? universitarios? privados", t):
        return "Institutos Universitarios Privados"
    if re.search(r"universidades? privadas", t):
        return "Universidades Privadas"
    return None  # total del sector u otro


# ---------------------------------------------------------------- descriptores de columna

def describir_columna(h: tuple[str, str, str]) -> dict:
    """Clasifica las partes del encabezado: año, medida, porcentaje, tasa y categorías."""
    partes = [p for p in h if p]
    d = {"anio": None, "medida": None, "pct": False, "tasa": False, "cats": []}
    for p in partes:
        n = _norm(p)
        if "tasa" in n:
            d["tasa"] = True
            continue
        if "%" in p or "porcentaje" in n:
            d["pct"] = True
        if es_anio(p):
            d["anio"] = int(p)
            continue
        m = medida_de(p)
        if m and len(n.replace("%", "").strip()) <= 22:
            d["medida"] = m
            continue
        if "universitarias de gestion" in n or "periodo" in n or GENERICOS.match(n.replace("%", "").strip()):
            continue
        d["cats"].append(p.replace("%", "").strip())
    return d


# ---------------------------------------------------------------- interpretación por tipo

def _cat_simple(cats, normal=None):
    if not cats:
        return "Total"
    c = cats[-1]
    if es_total(c):
        return "Total"
    return normal(c) if normal else c


def interpretar(tipo: str, nivel: str, d: dict, titulo: str):
    """Devuelve (medida, [(dim, cat), ...]) o None si la columna no aplica."""
    if d["tasa"]:
        return None
    cats = d["cats"]
    med = d["medida"]
    if tipo in ("serie", "pregrado"):
        if d["anio"] is None:
            return None
        return (med or "egresados"), []
    if tipo == "genero":
        if d["pct"] or med is None:
            return None
        g = _cat_simple(cats)
        g = {"mujeres": "Mujeres", "varones": "Varones"}.get(_norm(g), g)
        return med, [("genero", g)]
    if tipo == "edad":
        if d["pct"]:
            return None
        e = _cat_simple(cats)
        e = re.sub(r"(?i)hasta\s*19", "Hasta 19", e)
        return "egresados", [("edad", e)]
    if tipo == "rama":
        if med is None:
            return None
        r = "Total" if not cats or es_total(cats[0]) else (rama_canonica(cats[0]) or cats[0])
        return med, [("rama", r)]
    if tipo == "disciplina":
        if med is None:
            return None
        rama = rama_de_titulo(titulo)
        disc = None
        for c in cats:
            rc = rama_canonica(c)
            if rc and not _norm(c).startswith("total") and rc != "Sin Rama":
                rama = rama or rc
            elif rc and _norm(c).startswith("total"):
                rama = rama or rc
                disc = "Total"
            elif es_total(c):
                disc = "Total"
            elif rc == "Sin Rama":
                rama = rama or rc
            else:
                disc = c
        if disc is None:
            disc = "Total" if rama != "Sin Rama" else "Sin Disciplina"
        return med, [("rama", rama or "Desconocida"), ("disciplina", disc)]
    if tipo == "region_rama" and nivel != "posgrado":  # pregrado_grado
        if not cats or (len(cats) == 1 and es_total(cats[0])):
            return "egresados", [("region", "Total"), ("rama", "Total")]
        reg = region_canonica(cats[0])
        rama = "Total"
        if len(cats) > 1:
            c = cats[-1]
            if es_total(c) or region_canonica(c) == reg:
                rama = "Total"
            else:
                rama = rama_canonica(c) or c
        return "egresados", [("region", reg), ("rama", rama)]
    if tipo == "modalidad":
        if med is None:
            med = "egresados"
        m = _cat_simple(cats)
        m = {"a distancia": "A distancia", "presencial": "Presencial"}.get(_norm(m), m)
        return med, [("modalidad", m)]
    if tipo in ("instruccion_madre", "instruccion_padre", "clima_educativo"):
        if d["pct"]:
            return None
        dim = {"instruccion_madre": "nivel_educativo_madre", "instruccion_padre": "nivel_educativo_padre",
               "clima_educativo": "clima_educativo"}[tipo]
        return "egresados", [(dim, _cat_simple(cats))]
    if tipo == "tipo_titulo":
        tt = _cat_simple(cats, lambda c: TIPOS_TITULO.get(_norm(c), c))
        return "egresados", [("tipo_titulo", tt)]
    if tipo in ("rama_disciplina", "region_rama"):  # posgrado: filas = categorías
        if med is None and tipo == "rama_disciplina":
            return None
        if tipo == "rama_disciplina" and not cats:
            return None
        tt = _cat_simple(cats, lambda c: TIPOS_TITULO.get(_norm(c), c))
        return (med or "egresados"), [("tipo_titulo", tt)]
    return None


# ---------------------------------------------------------------- armado

REGIONES_CPRES = {"bonaerense", "centro", "centro-este", "centro-oeste", "metropolitana", "noreste",
                  "noroeste", "nuevo cuyo", "sur", "metropolitano"}


def _filas_categoria_posgrado(tipo: str, etiquetas: list[str]) -> dict[str, tuple]:
    """En posgrado rama/disciplina y región/rama la etiqueta de fila es jerárquica."""
    out = {}
    actual = "Total"
    for e in etiquetas:
        n = _norm(e)
        if tipo == "rama_disciplina":
            rc = rama_canonica(e)
            if es_total(e) and not rc:
                out[e] = (("rama", "Total"), ("disciplina", "Total"))
            elif rc:
                actual = rc
                out[e] = (("rama", rc), ("disciplina", "Total"))
            else:
                out[e] = (("rama", actual), ("disciplina", e))
        else:
            reg = region_canonica(e)
            if es_total(e) and not rama_canonica(e) and _norm(reg) not in REGIONES_CPRES:
                out[e] = (("region", "Total"), ("rama", "Total"))
            elif _norm(reg) in REGIONES_CPRES:
                actual = reg
                out[e] = (("region", reg), ("rama", "Total"))
            else:
                out[e] = (("region", actual), ("rama", rama_canonica(e) or e))
    return out


def normalizar_cuadro(cc: CuadroCatalogado) -> pd.DataFrame:
    if cc.tipo is None:
        return pd.DataFrame(columns=COLUMNAS)
    for ed, cap, tipo, sectores, _ in CUADROS_DESCARTADOS:
        if cc.edicion == ed and cc.capitulo == cap and cc.tipo == tipo and cc.sector in sectores:
            return pd.DataFrame(columns=COLUMNAS)
    c = cc.cuadro
    t_norm = _norm(c.titulo)
    if ("porcentaj" in t_norm or "porcentual" in t_norm) and "absolut" not in t_norm:
        return pd.DataFrame(columns=COLUMNAS)  # cuadro sólo en porcentajes (el absoluto es otro cuadro)
    nivel = "posgrado" if cc.capitulo == "3" else ("pregrado" if cc.tipo == "pregrado" else "pregrado_grado")
    anio_tit = anio_de_titulo(c.titulo)
    d = c.datos.copy()
    d = d[(d.etiqueta != "") & ~d.etiqueta.str.fullmatch(r"[-–.…*/\s]+")]  # etiquetas que son sólo signos
    if d.empty:
        return pd.DataFrame(columns=COLUMNAS)

    cols = d[["h1", "h2", "h3"]].drop_duplicates()
    interp = {}
    for h in cols.itertuples(index=False):
        desc = describir_columna(tuple(h))
        r = interpretar(cc.tipo, nivel, desc, c.titulo)
        if r is not None:
            interp[tuple(h)] = (desc, r)
    if not interp:
        return pd.DataFrame(columns=COLUMNAS)

    filas_cat = None
    if nivel == "posgrado" and cc.tipo in ("rama_disciplina", "region_rama"):
        filas_cat = _filas_categoria_posgrado(cc.tipo, list(dict.fromkeys(d.sort_values("fila").etiqueta)))

    # grupo institucional: el último subtotal visto hacia arriba
    grupo_por_fila = {}
    grupo = None
    for fila, et in d[["fila", "etiqueta"]].drop_duplicates().sort_values("fila").itertuples(index=False):
        g = grupo_de_total(et, cc.sector)
        if g:
            grupo = g
        grupo_por_fila[fila] = grupo if not es_total(et) else g

    registros = []
    for r in d.itertuples(index=False):
        key = (r.h1, r.h2, r.h3)
        if key not in interp:
            continue
        desc, (medida, dims) = interp[key]
        dims = list(dims)
        if filas_cat is not None:
            dims = list(filas_cat[r.etiqueta]) + dims
        anio = desc["anio"] if desc["anio"] is not None else (anio_tit or cc.edicion)
        dims += [(None, None)] * (3 - len(dims))
        registros.append((
            cc.edicion, anio, nivel, cc.sector, cc.tipo, c.numero, c.hoja, r.etiqueta,
            es_total(r.etiqueta), grupo_por_fila.get(r.fila), medida,
            dims[0][0], dims[0][1], dims[1][0], dims[1][1], dims[2][0], dims[2][1],
            r.valor, r.estado,
        ))
    out = pd.DataFrame(registros, columns=COLUMNAS)
    # Celdas de texto en columnas de etiquetas secundarias ("Rama y disciplina") no son datos.
    out = out[out.estado != "texto"]
    # Si dos columnas describen lo mismo (p. ej. una columna "Total" de porcentajes sin "%"
    # en el encabezado), se conserva la primera (la de valores absolutos, a la izquierda).
    claves = ["etiqueta", "anio", "medida", "dim_1", "cat_1", "dim_2", "cat_2", "dim_3", "cat_3"]
    out = out.drop_duplicates(subset=claves, keep="first")

    # Nivel educativo de los padres (2023+): las celdas son proporciones del Total.
    if cc.tipo in ("instruccion_madre", "instruccion_padre", "clima_educativo") and not out.empty:
        out = _proporciones_a_conteos(out)
    return out


def _proporciones_a_conteos(out: pd.DataFrame) -> pd.DataFrame:
    """Nivel educativo de los padres (2023+): las celdas de categoría vienen como
    proporción (0-1) o porcentaje (0-100) del Total de la fila, según el cuadro y la fila.
    Se detecta fila por fila con la suma de las categorías y se reconstruyen los conteos."""
    tot = out[out.cat_1 == "Total"].groupby("etiqueta").valor.first()
    resto = out[out.cat_1 != "Total"].copy()
    if resto.empty:
        return out
    suma = resto.groupby("etiqueta").valor.sum()
    escala = pd.Series(np.nan, index=suma.index)
    escala[(suma > 0.97) & (suma < 1.03)] = 1.0
    escala[(suma > 97) & (suma < 103)] = 100.0
    es_prop = resto.etiqueta.map(escala).notna()
    prop = resto[es_prop].copy()
    prop["valor"] = prop.valor / prop.etiqueta.map(escala)
    prop["medida"] = "proporcion"
    conv = resto[es_prop].copy()
    conv["valor"] = prop.valor * conv.etiqueta.map(tot)
    conv.loc[conv.estado == "ok", "estado"] = "calculado"
    return pd.concat([out[out.cat_1 == "Total"], conv, resto[~es_prop], prop], ignore_index=True)


def normalizar(catalogo: list[CuadroCatalogado]) -> pd.DataFrame:
    partes = [normalizar_cuadro(cc) for cc in catalogo if cc.tipo]
    partes = [p for p in partes if not p.empty]
    df = pd.concat(partes, ignore_index=True)
    # Los conteos se publican como enteros; el ruido de punto flotante (377.0000000002) se redondea.
    es_conteo = df.medida != "proporcion"
    df.loc[es_conteo & (df.estado == "ok"), "valor"] = df.loc[es_conteo & (df.estado == "ok"), "valor"].round(0)
    return df
