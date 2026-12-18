"""Tests unitarios de las reglas de parseo (no necesitan los ZIP)."""
import math

import pandas as pd
import pytest

from graduados.catalogo import _norm, clasificar
from graduados.egresados import (describir_columna, es_total, grupo_de_total, interpretar, medida_de,
                                 _proporciones_a_conteos)
from graduados.extraer import _puntaje
from graduados.lector import parsear_valor


@pytest.mark.parametrize("txt,esperado", [
    (1234, (1234.0, "ok")), ("1.234,5", (1234.5, "ok")), ("12,5", (12.5, "ok")),
    ("-", (None, "no_corresponde")), ("…", (None, "no_declarado")), ("...", (None, "no_declarado")),
    ("*", (None, "en_validacion")), ("NDI", (None, "no_disponible")), ("///", (None, "no_calculable")),
])
def test_parsear_valor(txt, esperado):
    v, e = parsear_valor(txt)
    assert e == esperado[1]
    if esperado[0] is None:
        assert math.isnan(v)
    else:
        assert v == pytest.approx(esperado[0])


@pytest.mark.parametrize("parte,medida", [
    ("Egresadas/os", "egresados"), ("Egresdadas/os", "egresados"), ("EGR", "egresados"),
    ("Nuevas/os Inscriptas/os", "nuevos_inscriptos"), ("NI", "nuevos_inscriptos"),
    ("Estudiantes %", "estudiantes"), ("Reinscriptos", "reinscriptos"),
    ("Nuevo Cuyo", None), ("Este", None), ("Especialización", None),
])
def test_medida_de(parte, medida):
    assert medida_de(parte) == medida


def test_subtotales():
    assert es_total("Total de las Instituciones")
    assert es_total("Universidades Privadas")          # 2018: sin la palabra "Total"
    assert es_total("Institutos Universitarios")        # 2017
    assert not es_total("Austral")
    assert grupo_de_total("Total Universidades Nacionales") == "Universidades Nacionales"
    assert grupo_de_total("Total Institutos Universitarios", "privado") == "Institutos Universitarios Privados"
    assert grupo_de_total("Universidades Privadas") == "Universidades Privadas"
    assert grupo_de_total("Total de las Instituciones") is None


def test_clasificar_titulos():
    t = "Egresados de títulos de pregrado y grado por género según institución. Año 2024"
    assert clasificar("2", t, "2.1.5") == "genero"
    t = "Egresados de títulos de pregrado y grado por Región CPRES y Rama de estudio según institución"
    assert clasificar("2", t, "2.1.22") == "region_rama"
    t = "Egresados de títulos de posgrados por tipo de título. Instituciones de gestión estatal. Año 2014"
    assert clasificar("3", t, "3.1.6") == "tipo_titulo"
    assert _norm("Egresadas/os  de Títulos (1)") == "egresados de titulos"


def test_interpretar_region_rama():
    d = describir_columna(("", "Región Nuevo Cuyo", "Sin Rama"))
    assert interpretar("region_rama", "pregrado_grado", d, "") == ("egresados", [("region", "Nuevo Cuyo"), ("rama", "Sin Rama")])
    d = describir_columna(("", "Total Regiones", ""))
    assert interpretar("region_rama", "pregrado_grado", d, "") == ("egresados", [("region", "Total"), ("rama", "Total")])


def test_interpretar_genero_ignora_porcentajes():
    assert interpretar("genero", "pregrado_grado", describir_columna(("Egresados %", "Mujeres", "")), "") is None
    assert interpretar("genero", "pregrado_grado", describir_columna(("Egresados", "Mujeres", "")), "") == \
        ("egresados", [("genero", "Mujeres")])


def test_proporciones_por_fila():
    # una fila en proporción (suma 1), otra en porcentaje (suma 100)
    filas = [("A", "Total", 200), ("A", "X", 0.25), ("A", "Y", 0.75),
             ("B", "Total", 50), ("B", "X", 40.0), ("B", "Y", 60.0)]
    df = pd.DataFrame([{"etiqueta": e, "cat_1": c, "valor": v, "estado": "ok", "medida": "egresados"}
                       for e, c, v in filas])
    out = _proporciones_a_conteos(df)
    conteo = out[out.medida == "egresados"].set_index(["etiqueta", "cat_1"]).valor
    assert conteo[("A", "X")] == pytest.approx(50)
    assert conteo[("B", "Y")] == pytest.approx(30)
    prop = out[out.medida == "proporcion"].set_index(["etiqueta", "cat_1"]).valor
    assert prop[("B", "X")] == pytest.approx(0.4)


def test_puntaje_nombres_zip():
    assert _puntaje("Gestión") < _puntaje("Gesti¢n")
