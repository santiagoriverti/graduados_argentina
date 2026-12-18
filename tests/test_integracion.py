"""Tests de integración: requieren haber corrido el pipeline (data/procesado/)."""
from pathlib import Path

import pandas as pd
import pytest

PROC = Path(__file__).resolve().parents[1] / "data" / "procesado"
pytestmark = pytest.mark.skipif(not (PROC / "egresados_largo.parquet").exists(),
                                reason="correr primero: python run_pipeline.py")


@pytest.fixture(scope="module")
def cons():
    return pd.read_parquet(PROC / "egresados_largo.parquet")


@pytest.fixture(scope="module")
def panel():
    return pd.read_parquet(PROC / "panel_egresados_institucion_anio.parquet")


def _v(df, **kw):
    m = pd.Series(True, index=df.index)
    for k, v in kw.items():
        m &= df[k].eq(v)
    r = df[m]
    assert len(r) == 1, f"{kw}: {len(r)} filas"
    return r.valor.iloc[0]


# Valores leídos a mano de los Excel del anuario
def test_total_estatal_2022(cons):
    assert _v(cons, nivel="pregrado_grado", sector="estatal", tipo="serie", medida="egresados",
              etiqueta="Total Instituciones Estatales", anio=2022) == 98728


def test_uba_serie(cons):
    uba = cons[(cons.institucion_id == "EST-buenos-aires") & (cons.tipo == "serie")
               & (cons.nivel == "pregrado_grado") & (cons.medida == "egresados")].set_index("anio").valor
    assert uba[2020] == 7725 and uba[2021] == 18936 and uba[2022] == 25970


def test_genero_suma(cons):
    g = cons[(cons.tipo == "genero") & (cons.medida == "egresados") & cons.institucion_id.notna()
             & (cons.estado == "ok")]
    p = g.pivot_table(index=["institucion_id", "anio"], columns="cat_1", values="valor")
    p = p.dropna(subset=["Total", "Mujeres", "Varones"])
    assert ((p.Mujeres + p.Varones - p.Total).abs() <= 1).mean() > 0.99


def test_sin_duplicados(cons):
    clave = ["nivel", "sector", "tipo", "institucion_id", "etiqueta", "anio", "medida",
             "dim_1", "cat_1", "dim_2", "cat_2", "dim_3", "cat_3"]
    assert not cons.duplicated(clave).any()


def test_gran_rosario_no_se_pierde(panel):
    # Pasó de Instituto a Universidad; las ediciones nuevas ponen "-" en sus años previos.
    gr = panel[panel.institucion_id == "PRI-gran-rosario"].set_index("anio").egresados_pregrado_grado
    assert gr[2017] == 233


def test_sin_cuadros_porcentaje(cons):
    assert cons[(cons.medida != "proporcion") & (cons.estado == "ok")].valor.ge(0).all()
    # ningún conteo de género por institución puede ser < 1 y no entero (sería un %)
    g = cons[(cons.tipo == "genero") & (cons.estado == "ok")]
    assert (g.valor % 1 == 0).all()


def test_cobertura(panel):
    assert panel.anio.min() <= 2005 and panel.anio.max() == 2024
    t = panel.groupby("anio").egresados_pregrado_grado.sum()
    assert 140_000 < t[2024] < 150_000
