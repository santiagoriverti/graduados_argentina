"""Consolidación entre ediciones.

Cada edición repite años anteriores (ventana de 11 años en la serie de grado). Para
cada celda (nivel, sector, tipo, institución/etiqueta, año, medida, dimensiones) se
conserva el valor de la edición más reciente que publica un número y se registra si alguna edición anterior
publicó un valor distinto.
"""
from __future__ import annotations

import pandas as pd

CLAVE = ["nivel", "sector", "tipo", "clave_fila", "anio", "medida", "dim_1", "cat_1", "dim_2", "cat_2", "dim_3", "cat_3"]


def _clave_fila(df: pd.DataFrame) -> pd.Series:
    return df.institucion_id.fillna("TOTAL::" + df.etiqueta)


def consolidar(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Devuelve (consolidado, discrepancias entre ediciones)."""
    d = df.copy()
    d["clave_fila"] = _clave_fila(d)
    for c in ["dim_1", "cat_1", "dim_2", "cat_2", "dim_3", "cat_3"]:
        d[c] = d[c].fillna("")
    d = d.sort_values("edicion")
    # discrepancias: misma celda con valores numéricos distintos en ediciones distintas
    num = d[d.estado.isin(["ok", "calculado"])]
    agg = num.groupby(CLAVE, dropna=False).agg(
        n_ediciones=("edicion", "nunique"),
        valor_min=("valor", "min"),
        valor_max=("valor", "max"),
        ediciones=("edicion", lambda x: ",".join(map(str, sorted(set(x))))),
    )
    disc = agg[(agg.n_ediciones > 1) & ((agg.valor_max - agg.valor_min).abs() > 0.5)].reset_index()

    # Gana la edición más reciente que publica un número; si ninguna lo publica, la más
    # reciente a secas. Evita que una reclasificación (p. ej. Gran Rosario pasa de Instituto a
    # Universidad y las ediciones nuevas dejan "-" en sus años anteriores) borre el dato.
    d["_tiene_dato"] = d.estado.isin(["ok", "calculado"])
    d = d.sort_values(["_tiene_dato", "edicion"])
    ult = d.groupby(CLAVE, dropna=False).tail(1).drop(columns="_tiene_dato").copy()
    n_ed = d.groupby(CLAVE, dropna=False).edicion.nunique().rename("n_ediciones")
    ult = ult.join(n_ed, on=CLAVE)
    ult = ult.rename(columns={"edicion": "edicion_fuente"})
    for c in ["dim_1", "cat_1", "dim_2", "cat_2", "dim_3", "cat_3"]:
        ult[c] = ult[c].replace("", None)
    return ult.drop(columns=["clave_fila"]).reset_index(drop=True), disc


def panel_institucion_anio(cons: pd.DataFrame) -> pd.DataFrame:
    """Panel ancho: una fila por institución y año con egresados de grado, pregrado y posgrado."""
    s = cons[(cons.tipo.isin(["serie", "pregrado"])) & cons.medida.eq("egresados") & cons.institucion_id.notna()]
    s = s.assign(col=s.nivel.map({"pregrado_grado": "egresados_pregrado_grado",
                                  "pregrado": "egresados_solo_pregrado",
                                  "posgrado": "egresados_posgrado"}))
    p = s.pivot_table(index=["institucion_id", "anio"], columns="col", values="valor", aggfunc="first")
    est = s.pivot_table(index=["institucion_id", "anio"], columns="col", values="estado", aggfunc="first")
    est.columns = [c.replace("egresados_", "estado_") for c in est.columns]
    out = p.join(est).reset_index()
    out["anio"] = out.anio.astype(int)
    info = s.groupby("institucion_id")[["sector", "nombre_canonico"]].first()
    return info.join(out.set_index("institucion_id")).reset_index().sort_values(["sector", "nombre_canonico", "anio"])
