"""Validaciones de consistencia de la tabla de egresados."""
from __future__ import annotations

import re

import pandas as pd

from .catalogo import _norm

def _md(df: pd.DataFrame) -> str:
    """Tabla markdown sin depender de tabulate."""
    cols = list(df.columns)
    fmt = lambda v: f"{v:,.1f}" if isinstance(v, float) else str(v)
    filas = ["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
    filas += ["| " + " | ".join(fmt(v) for v in r) + " |" for r in df.itertuples(index=False)]
    return "\n".join(filas)


DIMS = ["dim_1", "cat_1", "dim_2", "cat_2", "dim_3", "cat_3"]


def _es_total_sector(etiqueta: str) -> bool:
    t = _norm(etiqueta)
    return bool(re.match(r"^total (de las |de )?(instituciones|general$|regiones$)", t)) or t == "total general"


def suma_vs_total(df: pd.DataFrame, tolerancia: float = 0.5) -> pd.DataFrame:
    """Suma de instituciones vs. fila 'Total ...' del sector, por cuadro y celda."""
    d = df[df.medida.ne("proporcion") & df.tipo.ne("rama_disciplina") &
           ~(df.nivel.eq("posgrado") & df.tipo.eq("region_rama"))].copy()
    for c in DIMS:
        d[c] = d[c].fillna("")
    claves = ["edicion", "nivel", "sector", "tipo", "cuadro", "hoja", "anio", "medida"] + DIMS
    inst = d[d.institucion_id.notna() & d.estado.isin(["ok", "calculado"])]
    suma = inst.groupby(claves).valor.sum().rename("suma_instituciones")
    tot = d[d.es_total & d.etiqueta.map(_es_total_sector) & d.estado.eq("ok")]
    tot = tot.groupby(claves).valor.first().rename("total_publicado")
    r = pd.concat([suma, tot], axis=1).dropna().reset_index()
    r["diferencia"] = r.suma_instituciones - r.total_publicado
    r["ok"] = r.diferencia.abs() <= tolerancia
    return r


def coherencia_entre_cuadros(df: pd.DataFrame) -> pd.DataFrame:
    """Egresados totales de una institución en un año según cada cuadro de la misma edición."""
    d = df[df.medida.eq("egresados") & df.institucion_id.notna() & df.estado.isin(["ok"])
           & df.nivel.isin(["pregrado_grado", "posgrado"])]
    total = d[(d.cat_1.fillna("Total") == "Total") & (d.cat_2.fillna("Total") == "Total")
              & d.tipo.isin(["serie", "genero", "rama", "modalidad", "region_rama", "tipo_titulo", "edad",
                             "clima_educativo"])]
    total = total[total.anio == total.edicion]  # sólo el año propio de cada edición
    p = total.pivot_table(index=["edicion", "nivel", "sector", "institucion_id", "anio"], columns="tipo",
                          values="valor", aggfunc="first")
    ref = p["serie"]
    otras = [c for c in p.columns if c != "serie"]
    p["max_desvio"] = p[otras].sub(ref, axis=0).abs().max(axis=1)
    return p.reset_index()


def resumen(sv: pd.DataFrame, coh: pd.DataFrame, disc: pd.DataFrame, cons: pd.DataFrame,
            csv: pd.DataFrame | None = None) -> str:
    lin = ["# Reporte de validación", ""]
    lin.append("## 1. Suma de instituciones vs. total publicado")
    lin.append(f"- Celdas comparadas: {len(sv):,}")
    lin.append(f"- Coinciden (±0,5): {sv.ok.sum():,} ({sv.ok.mean():.1%})")
    malas = sv[~sv.ok]
    if len(malas):
        top = (malas.assign(absdif=malas.diferencia.abs())
               .groupby(["edicion", "nivel", "sector", "tipo", "cuadro"]).agg(
                   celdas=("ok", "size"), max_dif=("absdif", "max")).sort_values("max_dif", ascending=False).head(15))
        lin += ["", "Cuadros con más diferencia:", "", _md(top.reset_index())]
    lin += ["", "## 2. Coherencia entre cuadros de la misma edición (total por institución)"]
    c = coh.dropna(subset=["max_desvio"])
    lin.append(f"- Institución-año comparados: {len(c):,}; con desvío > 0: {(c.max_desvio > 0.5).sum():,}")
    if (c.max_desvio > 0.5).any():
        lin += ["", _md(c[c.max_desvio > 0.5].sort_values("max_desvio", ascending=False).head(15))]
    lin += ["", "## 3. Discrepancias entre ediciones (misma celda, distinto valor)"]
    lin.append(f"- Celdas publicadas en >1 edición con valores distintos: {len(disc):,}")
    if len(disc):
        lin += ["", _md(disc.groupby(["nivel", "sector", "tipo"]).size().rename("celdas").reset_index())]
    lin += ["", "## 4. Cobertura del panel consolidado de egresados", ""]
    e = cons[cons.medida.eq("egresados") & cons.institucion_id.notna() & cons.tipo.isin(["serie", "pregrado"])]
    cob = e.groupby(["nivel", "sector"]).agg(instituciones=("institucion_id", "nunique"), anio_min=("anio", "min"),
                                             anio_max=("anio", "max"), celdas=("valor", "size"),
                                             con_dato=("estado", lambda x: (x == "ok").sum()))
    lin.append(_md(cob.reset_index()))
    if csv is not None and len(csv):
        dif = csv[~csv.coincide & ~csv.cero_vs_guion]
        lin += ["", "## 5. Excel vs. CSV oficiales 2020-2022 (serie de egresados de grado)",
                f"- Celdas comparadas: {len(csv):,}; idénticas: {csv.coincide.sum():,}; "
                f"0 vs. '-': {csv.cero_vs_guion.sum():,}; otras diferencias: {len(dif):,}"]
        if len(dif):
            lin += ["", _md(dif.groupby(["edicion", "sector", "etiqueta"]).size().rename("celdas").reset_index())]
    return "\n".join(lin) + "\n"


def contra_csv(largo: pd.DataFrame, dir_csv) -> pd.DataFrame:
    """Compara las series de egresados de grado (C 2.x.3) con los CSV oficiales 2020-2022.

    dir_csv: carpeta con los ZIP/carpetas 'anuario_csv_<año>' descargados de la SPU.
    Devuelve una fila por (edición, sector, etiqueta, año) con ambos valores.
    """
    from pathlib import Path
    filas = []
    for ed in (2020, 2021, 2022):
        for sector, num in (("estatal", "2_1_3"), ("privado", "2_2_3")):
            for f in Path(dir_csv).glob(f"anuario_csv_{ed}/**/Cuadro_{num}.csv"):
                c = pd.read_csv(f, sep="|", dtype=str, encoding="utf-8")
                cols = [col for col in c.columns[1:] if re.fullmatch(r"_\d{4}", col)]
                for _, r in c.iterrows():
                    for col in cols:
                        v = r[col]
                        filas.append((ed, sector, str(r.iloc[0]).strip(), int(col[1:]),
                                      float(v) if isinstance(v, str) and v.strip() else float("nan")))
    csv = pd.DataFrame(filas, columns=["edicion", "sector", "etiqueta", "anio", "valor_csv"])
    ex = largo[largo.nivel.eq("pregrado_grado") & largo.tipo.eq("serie") & largo.medida.eq("egresados")
               & largo.edicion.isin([2020, 2021, 2022])][["edicion", "sector", "etiqueta", "anio", "valor"]]
    ex = ex.assign(etiqueta=ex.etiqueta.str.strip())
    m = csv.merge(ex, on=["edicion", "sector", "etiqueta", "anio"], how="outer", indicator=True)
    m["coincide"] = (m.valor_csv.fillna(-1) - m.valor.fillna(-1)).abs() < 0.5
    # "0" en el CSV y "-" (no corresponde) en el Excel expresan lo mismo
    m["cero_vs_guion"] = ~m.coincide & (m.valor_csv.fillna(0) == 0) & (m.valor.fillna(0) == 0)
    return m.drop(columns="_merge")
