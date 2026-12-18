"""Exportación a un único Excel consolidado y normalizado, listo para análisis.

Hojas:
    LEEME                 Qué es cada hoja, cómo filtrar sin contar dos veces, advertencias
    egresados             Tabla larga: una fila por institución x año x corte x categoría
    panel_inst_anio       Una fila por institución x año (totales de pregrado+grado, pregrado, posgrado)
    instituciones         Tabla maestra con provincia/localidad de la sede principal
    agregados_publicados  Totales y subtotales tal como los publica el anuario, y posgrado por rama/región
    otras_medidas         Estudiantes, nuevos inscriptos y reinscriptos (mismo formato que egresados)
    diccionario           Descripción de cada columna
    fuentes               Cuadros de origen (edición, archivo, hoja, título, notas)
    validacion            Resultados de los controles de consistencia
"""
from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd

from .config import DIR_PROCESADO, RAIZ

DIMENSIONES = ["genero", "edad", "rama", "disciplina", "region_cpres", "modalidad", "tipo_titulo",
               "nivel_educativo_madre", "nivel_educativo_padre", "clima_educativo"]
_DIM_COL = {"region": "region_cpres"}

CORTES = {
    "serie": "Total por institución y año (serie de 11 años de cada edición). Usar para totales.",
    "pregrado": "Sólo títulos de pregrado (subconjunto de pregrado_grado), desde 2017.",
    "genero": "Por género (Mujeres / Varones / Total).",
    "edad": "Por grupo de edad al egreso (2023-2024).",
    "rama": "Por rama de estudio.",
    "disciplina": "Por rama y disciplina (el nivel más fino de 'carrera' que publica el anuario).",
    "region_rama": "Por Región CPRES donde se dicta la oferta, y rama.",
    "modalidad": "Presencial / A distancia.",
    "instruccion_madre": "Por nivel educativo de la madre (2023-2024; conteos calculados desde proporciones).",
    "instruccion_padre": "Por nivel educativo del padre (2023-2024; conteos calculados desde proporciones).",
    "clima_educativo": "Por clima educativo del hogar (2023-2024; conteos calculados desde proporciones).",
    "tipo_titulo": "Posgrado por tipo de título (Doctorado / Maestría / Especialización).",
    "rama_disciplina": "Posgrado por rama, disciplina y tipo de título (sólo agregado por sector).",
}

DICCIONARIO = [
    ("anio", "Año académico (1/4 al 31/3 del año siguiente)."),
    ("nivel", "pregrado_grado (como lo publica el anuario: pregrado + grado), pregrado (sólo pregrado, subconjunto), posgrado."),
    ("sector", "estatal, privado, extranjero, internacional (gestión de la institución)."),
    ("corte", "Desagregación del cuadro de origen. Ver LEEME: NO sumar filas de cortes distintos."),
    ("institucion_id", "Identificador estable: <EST|PRI|EXT|INT>-<nombre normalizado>."),
    ("institucion", "Nombre canónico (corto, como en el anuario; ej. 'Buenos Aires' = UBA)."),
    ("grupo_institucion", "Universidades Nacionales/Provinciales/Privadas, Institutos Universitarios..."),
    ("provincia_sede", "Provincia de la SEDE PRINCIPAL (referencia manual). Una institución con sedes en varias provincias queda en una sola."),
    ("localidad_sede", "Localidad de la sede principal."),
    ("genero", "Mujeres, Varones o Total (sólo en corte=genero)."),
    ("edad", "Grupo de edad (sólo corte=edad)."),
    ("rama", "Ciencias Aplicadas / Básicas / de la Salud / Humanas / Sociales, Sin Rama, o Total."),
    ("disciplina", "Disciplina dentro de la rama (ej. Medicina, Derecho, Informática) o Total."),
    ("region_cpres", "Región CPRES de la oferta (Metropolitana, Bonaerense, Centro, Nuevo Cuyo, Noreste, Noroeste, Sur) o Total."),
    ("modalidad", "Presencial, A distancia o Total."),
    ("tipo_titulo", "Posgrado: Doctorado, Maestría, Especialización o Total."),
    ("nivel_educativo_madre / _padre", "Máximo nivel educativo alcanzado (2023-2024)."),
    ("clima_educativo", "Clima educativo del hogar (2023-2024)."),
    ("medida", "egresados (en la hoja egresados); estudiantes, nuevos_inscriptos, reinscriptos (en otras_medidas)."),
    ("valor", "Cantidad. Vacío si el anuario no publica número (ver estado)."),
    ("estado", "ok; calculado (derivado de una proporción); no_corresponde ('-'); no_declarado ('…'); en_validacion ('*'); no_disponible (NDI); vacio."),
    ("edicion_fuente", "Edición del anuario de la que sale el valor (la más reciente que lo publica con número)."),
    ("n_ediciones", "En cuántas ediciones se publicó esa misma celda."),
    ("cuadro, hoja", "Cuadro y hoja de Excel de origen dentro de esa edición."),
    ("etiqueta_publicada", "Texto de la fila tal como figura en el anuario."),
]


def _a_ancho(df: pd.DataFrame) -> pd.DataFrame:
    """dim_k/cat_k -> una columna por dimensión."""
    out = df.copy()
    for c in DIMENSIONES:
        out[c] = pd.Series(pd.NA, index=out.index, dtype="object")
    for k in (1, 2, 3):
        d, c = out[f"dim_{k}"], out[f"cat_{k}"]
        for dim in d.dropna().unique():
            col = _DIM_COL.get(dim, dim)
            m = d.eq(dim)
            out.loc[m, col] = c[m]
    return out


def _ubicacion() -> pd.DataFrame:
    return pd.read_csv(RAIZ / "referencias" / "instituciones_ubicacion.csv", dtype=str)


def preparar(cons: pd.DataFrame, maestra: pd.DataFrame) -> dict[str, pd.DataFrame]:
    ub = _ubicacion()
    inst = maestra.merge(ub, on="institucion_id", how="left")
    attrs = inst.set_index("institucion_id")[["nombre", "grupo_institucion", "provincia_sede", "localidad_sede"]]

    d = _a_ancho(cons)
    d = d.rename(columns={"tipo": "corte", "etiqueta": "etiqueta_publicada"})
    d["anio"] = d.anio.astype(int)
    d = d.join(attrs.rename(columns={"nombre": "institucion", "grupo_institucion": "grupo_inst_maestra"}),
               on="institucion_id")
    d["grupo_institucion"] = d.grupo_inst_maestra.fillna(d.grupo_institucion)

    cols = (["anio", "nivel", "sector", "corte", "institucion_id", "institucion", "grupo_institucion",
             "provincia_sede", "localidad_sede"] + DIMENSIONES +
            ["medida", "valor", "estado", "edicion_fuente", "n_ediciones", "cuadro", "hoja", "etiqueta_publicada"])
    es_inst = d.institucion_id.notna()
    orden = ["nivel", "sector", "corte", "institucion", "anio"]
    egr = d[es_inst & d.medida.eq("egresados")].sort_values(orden)[cols]
    otras = d[es_inst & d.medida.isin(["estudiantes", "nuevos_inscriptos", "reinscriptos"])].sort_values(orden)[cols]
    agr = d[~es_inst & d.medida.ne("proporcion")].sort_values(["nivel", "sector", "corte", "anio"])
    agr = agr[["anio", "nivel", "sector", "corte", "etiqueta_publicada", "grupo_institucion"] + DIMENSIONES +
              ["medida", "valor", "estado", "edicion_fuente", "cuadro", "hoja"]]

    # panel institución x año
    s = egr[egr.corte.isin(["serie", "pregrado"])]
    s = s.assign(col=s.nivel.map({"pregrado_grado": "egresados_pregrado_grado", "pregrado": "egresados_solo_pregrado",
                                  "posgrado": "egresados_posgrado"}))
    panel = s.pivot_table(index=["institucion_id", "anio"], columns="col", values="valor", aggfunc="first").reset_index()
    panel = panel.join(attrs, on="institucion_id").rename(columns={"nombre": "institucion"})
    panel = panel.merge(inst[["institucion_id", "sector"]], on="institucion_id", how="left")
    for c in ["egresados_pregrado_grado", "egresados_solo_pregrado", "egresados_posgrado"]:
        if c not in panel:
            panel[c] = pd.NA
    panel["egresados_solo_grado_aprox"] = panel.egresados_pregrado_grado - panel.egresados_solo_pregrado
    panel = panel[["anio", "institucion_id", "institucion", "sector", "grupo_institucion", "provincia_sede",
                   "localidad_sede", "egresados_pregrado_grado", "egresados_solo_pregrado",
                   "egresados_solo_grado_aprox", "egresados_posgrado"]].sort_values(["sector", "institucion", "anio"])

    inst_out = inst[["institucion_id", "nombre", "sector", "grupo_institucion", "provincia_sede", "localidad_sede",
                     "confianza", "nota", "etiquetas_publicadas", "primer_anio_con_dato", "ultimo_anio_con_dato",
                     "niveles", "eventos"]].rename(columns={"nombre": "institucion", "confianza": "confianza_ubicacion",
                                                             "nota": "nota_ubicacion"})
    return {"egresados": egr, "panel_inst_anio": panel, "instituciones": inst_out,
            "agregados_publicados": agr, "otras_medidas": otras}


def _leeme(hojas: dict[str, pd.DataFrame], stats: dict) -> pd.DataFrame:
    e = hojas["egresados"]
    lin = [
        ("Graduados universitarios de Argentina - Anuarios de Estadísticas Universitarias (SPU), ediciones 2014 a 2024", ""),
        ("Generado", date.today().isoformat()),
        ("Fuente", "https://www.argentina.gob.ar/educacion/universidades/informacion/publicaciones/anuarios"),
        ("Código", "https://github.com/santiagoriverti/graduados_argentina"),
        ("Cobertura", f"pregrado+grado {int(e[e.nivel == 'pregrado_grado'].anio.min())}-{int(e.anio.max())}; "
                      f"posgrado {int(e[e.nivel == 'posgrado'].anio.min())}-{int(e.anio.max())}; "
                      f"{hojas['instituciones'].shape[0]} instituciones"),
        ("", ""),
        ("HOJAS", ""),
        ("egresados", f"{len(e):,} filas. Una por institución x año x corte x categoría. Hoja principal."),
        ("panel_inst_anio", "Una fila por institución y año: el atajo para series de totales."),
        ("instituciones", "Tabla maestra: sector, grupo, provincia y localidad de la sede principal."),
        ("agregados_publicados", "Totales/subtotales publicados por el anuario (para control) y posgrado por rama/región (sin apertura por institución)."),
        ("otras_medidas", "Estudiantes, nuevos inscriptos y reinscriptos, con el mismo formato."),
        ("diccionario / fuentes / validacion", "Columnas, cuadros de origen y controles de consistencia."),
        ("", ""),
        ("CÓMO USAR LA HOJA egresados SIN CONTAR DOS VECES", ""),
        ("1", "Filtrar SIEMPRE un único valor de 'corte'. Cada corte es una vista distinta de los mismos egresados."),
        ("2", "Total por institución y año: corte = serie (o usar panel_inst_anio)."),
        ("3", "Dentro de un corte, excluir las filas con categoría 'Total' antes de sumar (ej. genero = Total)."),
        ("4", "nivel 'pregrado' es un SUBCONJUNTO de 'pregrado_grado': no sumarlos."),
        ("5", "Por provincia: agrupar por provincia_sede (aproximación: sede principal). Por región real de dictado: corte = region_rama."),
        ("6", "Por 'carrera': el anuario llega a disciplina (corte = disciplina); no publica carreras individuales."),
        ("", ""),
        ("ADVERTENCIAS", ""),
        ("Egresado", "Es un título otorgado, no una persona: quien obtiene dos títulos cuenta dos veces."),
        ("Años", "Los cortes (género, disciplina, región...) existen una edición por año; la serie total cubre 11 años por edición."),
        ("COVID", "2020-2021 afectados por la pandemia (caída en 2020 y rebote en 2021)."),
        ("Signos", "Valor vacío + estado indica el signo original: '-' no corresponde, '…' no declarado, '*' en validación."),
        ("Errores de fuente", "Ver hoja validacion y docs/estructura_datos_anuarios.md en el repositorio."),
    ]
    if stats:
        lin += [("", ""), ("VALIDACIÓN", "")] + [(k, str(v)) for k, v in stats.items()]
    return pd.DataFrame(lin, columns=["clave", "descripcion"])


def escribir_excel(hojas: dict[str, pd.DataFrame], destino: Path, catalogo: pd.DataFrame | None = None,
                   validacion: pd.DataFrame | None = None, stats: dict | None = None) -> Path:
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    todas = {"LEEME": _leeme(hojas, stats or {}), **hojas,
             "diccionario": pd.DataFrame(DICCIONARIO, columns=["columna", "descripcion"])}
    todas["cortes"] = pd.DataFrame(list(CORTES.items()), columns=["corte", "descripcion"])
    if catalogo is not None:
        c = catalogo[catalogo.tipo.notna()].copy()
        c["notas"] = c.notas.str.slice(0, 1000)
        todas["fuentes"] = c.drop(columns=["n_celdas"], errors="ignore")
    if validacion is not None:
        todas["validacion"] = validacion
    with pd.ExcelWriter(destino, engine="xlsxwriter") as xw:
        wb = xw.book
        hdr = wb.add_format({"bold": True, "bg_color": "#DDEBF7", "border": 1, "text_wrap": True, "valign": "top"})
        for nombre, df in todas.items():
            df = df.astype(object).where(df.notna(), None)
            df.to_excel(xw, sheet_name=nombre, index=False)
            ws = xw.sheets[nombre]
            for j, col in enumerate(df.columns):
                ws.write(0, j, col, hdr)
                muestra = df[col].head(500).map(lambda v: len(str(v)) if v is not None else 0)
                ancho = min(max([len(str(col))] + muestra.tolist()) + 2, 60 if nombre != "LEEME" else 120)
                ws.set_column(j, j, ancho)
            if nombre != "LEEME" and len(df):
                ws.autofilter(0, 0, len(df), len(df.columns) - 1)
                ws.freeze_panes(1, 0)
    return destino


def exportar(destino: Path | None = None) -> Path:
    """Lee las salidas del pipeline en data/procesado y escribe el Excel único."""
    import json
    cons = pd.read_parquet(DIR_PROCESADO / "egresados_largo.parquet")
    maestra = pd.read_parquet(DIR_PROCESADO / "instituciones.parquet")
    catalogo = pd.read_parquet(DIR_PROCESADO / "catalogo_cuadros.parquet")
    hojas = preparar(cons, maestra)
    rep = (DIR_PROCESADO / "reporte_validacion.md").read_text(encoding="utf-8").splitlines()
    validacion = pd.DataFrame({"reporte_validacion": rep})
    stats = {}
    p = DIR_PROCESADO / "resumen_corrida.json"
    if p.exists():
        j = json.loads(p.read_text(encoding="utf-8"))
        stats = {"Suma de instituciones = total publicado": f"{j['suma_vs_total_ok']:.1%} de las celdas comparadas",
                 "Cuadros leídos / clasificados": f"{j['cuadros']} / {j['clasificados']}"}
    destino = destino or (DIR_PROCESADO / "graduados_argentina_consolidado.xlsx")
    return escribir_excel(hojas, destino, catalogo, validacion, stats)
