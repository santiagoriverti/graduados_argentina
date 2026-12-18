"""Pipeline completo: ZIP -> cuadros -> tabla larga de egresados -> panel + validaciones.

Uso:
    python -m graduados.pipeline            # desde src/ o con el paquete instalado
    python run_pipeline.py                  # desde la raíz del repo
"""
from __future__ import annotations

import argparse
import json
import time

import pandas as pd

from .catalogo import construir_catalogo
from .config import DIR_PROCESADO
from .consolidar import consolidar, panel_institucion_anio
from .egresados import normalizar
from .exportar import exportar
from .extraer import extraer_todo
from .instituciones import canonizar, construir_maestra
from .validar import coherencia_entre_cuadros, contra_csv, resumen, suma_vs_total


def _guardar(df: pd.DataFrame, nombre: str, csv: bool | str = True) -> None:
    """Parquet siempre; CSV (UTF-8) si csv=True, CSV comprimido si csv="gz"."""
    df.to_parquet(DIR_PROCESADO / f"{nombre}.parquet", index=False)
    if csv == "gz":
        df.to_csv(DIR_PROCESADO / f"{nombre}.csv.gz", index=False, encoding="utf-8", compression="gzip")
    elif csv:
        df.to_csv(DIR_PROCESADO / f"{nombre}.csv", index=False, encoding="utf-8")


def correr(ediciones: list[int] | None = None, dir_csv: str | None = None, excel: bool = True,
           log=print) -> dict:
    t0 = time.time()
    DIR_PROCESADO.mkdir(parents=True, exist_ok=True)

    log("1/6 Extrayendo ZIP...")
    archivos = extraer_todo()
    log(f"    {len(archivos)} libros de Excel")

    log("2/6 Leyendo y clasificando cuadros (capítulos 2 y 3)...")
    cat = construir_catalogo(ediciones=ediciones)
    clasif = [c for c in cat if c.tipo]
    log(f"    {len(cat)} cuadros leídos, {len(clasif)} de egresados clasificados")
    catalogo_df = pd.DataFrame([{
        "edicion": c.edicion, "archivo": c.archivo, "hoja": c.cuadro.hoja, "cuadro": c.cuadro.numero,
        "capitulo": c.capitulo, "sector": c.sector, "tipo": c.tipo, "titulo": c.cuadro.titulo,
        "n_celdas": len(c.cuadro.datos), "notas": " || ".join(c.cuadro.notas),
    } for c in cat])

    log("3/6 Normalizando a formato largo...")
    largo = canonizar(normalizar(clasif))
    log(f"    {len(largo):,} celdas")

    log("4/6 Tabla maestra de instituciones...")
    maestra = construir_maestra(largo)
    gmap = maestra.set_index("institucion_id").grupo_institucion
    largo["grupo_institucion"] = largo.institucion_id.map(gmap).fillna(largo.grupo_institucion)
    log(f"    {len(maestra)} instituciones")

    log("5/6 Consolidando ediciones...")
    cons, disc = consolidar(largo)
    panel = panel_institucion_anio(cons)
    log(f"    {len(cons):,} celdas consolidadas, {len(disc)} discrepancias entre ediciones")

    log("6/6 Validando...")
    sv = suma_vs_total(largo)
    coh = coherencia_entre_cuadros(largo)
    csv = contra_csv(largo, dir_csv) if dir_csv else None
    reporte = resumen(sv, coh, disc, cons, csv)

    _guardar(catalogo_df, "catalogo_cuadros")
    _guardar(largo, "egresados_largo_por_edicion", csv=False)
    _guardar(cons, "egresados_largo", csv="gz")
    _guardar(panel, "panel_egresados_institucion_anio")
    _guardar(maestra, "instituciones")
    _guardar(disc, "validacion_discrepancias_ediciones")
    _guardar(sv[~sv.ok], "validacion_suma_vs_total_fallas")
    _guardar(coh[coh.max_desvio > 0.5], "validacion_coherencia_fallas")
    (DIR_PROCESADO / "reporte_validacion.md").write_text(reporte, encoding="utf-8")

    stats = {"cuadros": len(cat), "clasificados": len(clasif), "celdas": len(largo),
             "celdas_consolidadas": len(cons), "instituciones": len(maestra),
             "suma_vs_total_ok": float(sv.ok.mean()), "segundos": round(time.time() - t0)}
    (DIR_PROCESADO / "resumen_corrida.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    if excel:
        log("Escribiendo Excel consolidado...")
        x = exportar()
        stats["excel"] = str(x)
        log(f"    {x.name} ({x.stat().st_size / 1e6:.1f} MB)")
    stats["segundos"] = round(time.time() - t0)
    log(f"Listo en {stats['segundos']} s. Salidas en {DIR_PROCESADO}")
    return stats


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--ediciones", type=int, nargs="*", help="Limitar a estas ediciones (default: todas)")
    ap.add_argument("--csv", help="Carpeta con los anuario_csv_2020..2022 descomprimidos, para validar contra ellos")
    ap.add_argument("--sin-excel", action="store_true", help="No escribir el Excel consolidado")
    a = ap.parse_args()
    correr(a.ediciones, a.csv, excel=not a.sin_excel)


if __name__ == "__main__":
    main()
