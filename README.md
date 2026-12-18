# graduados_argentina

Panel de **egresados universitarios de Argentina** (pregrado, grado y posgrado; por institución)
construido a partir de los *Anuarios de Estadísticas Universitarias* de la SPU, ediciones 2014 a 2024
(Adelanto). Fuente: <https://www.argentina.gob.ar/educacion/universidades/informacion/publicaciones/anuarios>.

La estructura de los datos de origen está documentada en
[docs/estructura_datos_anuarios.md](docs/estructura_datos_anuarios.md).

## Excel consolidado en un clic (Google Colab)

[![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/santiagoriverti/graduados_argentina/blob/main/notebooks/consolidar_anuarios.ipynb)

Abrí el notebook con el botón de arriba y ejecutá **Entorno de ejecución → Ejecutar todo**. En unos 5 minutos
procesa todos los anuarios y descarga **`graduados_argentina_consolidado.xlsx`**, un único archivo con todos los
datos normalizados, pensado como fuente para otros análisis:

| Hoja | Contenido |
|---|---|
| `LEEME` | Guía de uso: cómo filtrar sin contar dos veces, advertencias |
| `egresados` | Tabla larga (~166 mil filas): año × institución × corte, con columnas `genero`, `edad`, `rama`, `disciplina`, `region_cpres`, `modalidad`, `tipo_titulo`, `nivel_educativo_madre/padre`, `clima_educativo`, y `provincia_sede` / `localidad_sede` de la institución |
| `panel_inst_anio` | Una fila por institución y año: egresados de pregrado+grado, sólo pregrado, grado aprox. y posgrado |
| `instituciones` | Tabla maestra (sector, grupo, provincia y localidad de la sede principal) |
| `agregados_publicados` | Totales y subtotales del anuario; posgrado por rama y región |
| `otras_medidas` | Estudiantes, nuevos inscriptos y reinscriptos |
| `diccionario`, `cortes`, `fuentes`, `validacion` | Columnas, cortes, cuadros de origen y controles |

Ejemplo de uso en otro notebook:

```python
egr = pd.read_excel("graduados_argentina_consolidado.xlsx", sheet_name="egresados")
# egresados de pregrado+grado por año y provincia de la sede
egr.query("corte == 'serie' and nivel == 'pregrado_grado'").pivot_table(
    index="anio", columns="provincia_sede", values="valor", aggfunc="sum")
```

> La provincia es la de la **sede principal** (`referencias/instituciones_ubicacion.csv`, editable): una
> institución con sedes en varias provincias queda en una sola. Para la región donde efectivamente se dicta la
> oferta usar `corte == 'region_rama'`. El nivel más fino de "carrera" que publica el anuario es la **disciplina**.

## Uso

```bash
pip install -r requirements.txt
python run_pipeline.py                       # todas las ediciones (~2 min)
python run_pipeline.py --ediciones 2023 2024 # sólo algunas
python run_pipeline.py --csv data/csv_oficial  # además valida contra los CSV oficiales 2020-2022
python run_pipeline.py --sin-excel           # sin escribir el Excel consolidado (más rápido)
python -m pytest tests
```

Los ZIP del anuario van en `datos/` (nombre original de descarga). El pipeline:

1. **Extrae** los Excel de cada ZIP a `data/extraido/<edición>/` (re-decodifica nombres CP437/CP850/UTF-8 y omite copias duplicadas).
2. **Lee** cada hoja con un lector genérico de "cuadros de presentación" (`lector.py`): detecta títulos, tablas apiladas o lado a lado, encabezados de 1-3 niveles con celdas combinadas, subtotales, notas al pie y signos convencionales (`-`, `…`, `*`, `NDI`, `///`).
3. **Clasifica** cada cuadro por su título (`catalogo.py`), porque la numeración cambia entre ediciones.
4. **Normaliza** a formato largo (`egresados.py`): medida, dimensiones (género, edad, rama, disciplina, región, modalidad, tipo de título, nivel educativo de los padres), grupo institucional y año.
5. **Canoniza instituciones** (`instituciones.py`) con los alias editables de `referencias/instituciones_alias.csv` y eventos (sucesiones, cambios de sector) en `referencias/instituciones_eventos.csv`.
6. **Consolida ediciones** (`consolidar.py`): cada celda toma el valor de la edición más reciente que publica un número, y se registran las discrepancias entre ediciones.
7. **Valida** (`validar.py`) y escribe `data/procesado/reporte_validacion.md`.
8. **Exporta** el Excel único (`exportar.py`): `data/procesado/graduados_argentina_consolidado.xlsx` (no se versiona; lo genera el pipeline o el notebook).

## Salidas (`data/procesado/`)

| Archivo | Contenido |
|---|---|
| `panel_egresados_institucion_anio.{parquet,csv}` | Una fila por institución × año: `egresados_pregrado_grado`, `egresados_solo_pregrado` (desde 2017), `egresados_posgrado`, con su estado |
| `egresados_largo.{parquet,csv.gz}` | Todas las celdas consolidadas (una por institución × año × medida × dimensiones) |
| `egresados_largo_por_edicion.parquet` | Ídem sin consolidar (una fila por celda publicada en cada edición) |
| `instituciones.{parquet,csv}` | Tabla maestra: id estable, sector, grupo, etiquetas publicadas, años con dato, eventos |
| `catalogo_cuadros.{parquet,csv}` | Todos los cuadros leídos, con su clasificación, título y notas al pie |
| `reporte_validacion.md`, `validacion_*` | Resultados de las validaciones |

### Esquema de `egresados_largo`

| Columna | Descripción |
|---|---|
| `nivel` | `pregrado_grado` (como lo publica el anuario), `pregrado` (subconjunto, sólo títulos de pregrado), `posgrado` |
| `sector` | `estatal`, `privado`, `extranjero`, `internacional` |
| `tipo` | Cuadro de origen: `serie`, `pregrado`, `genero`, `edad`, `rama`, `disciplina`, `region_rama`, `modalidad`, `instruccion_madre`, `instruccion_padre`, `clima_educativo`, `tipo_titulo`, `rama_disciplina` |
| `anio` | Año académico (1/4 al 31/3 del año siguiente) |
| `institucion_id` | `<EST\|PRI\|EXT\|INT>-<slug>`; vacío en filas de total/subtotal |
| `etiqueta`, `es_total`, `grupo_institucion` | Etiqueta publicada y si es un total/subtotal |
| `medida` | `egresados`, `estudiantes`, `nuevos_inscriptos`, `reinscriptos`, `proporcion` |
| `dim_k`, `cat_k` | Hasta tres dimensiones (p. ej. `region`=`Sur`, `rama`=`Ciencias Básicas`) |
| `valor`, `estado` | Número y estado: `ok`, `calculado`, `no_corresponde` (`-`), `no_declarado` (`…`), `en_validacion` (`*`), `no_disponible` (NDI), `vacio` |
| `edicion_fuente`, `n_ediciones` | Edición de la que sale el valor y en cuántas se publicó |

## Advertencias para el análisis

- **Egresado = título otorgado**, no persona: quien obtiene dos títulos cuenta dos veces.
- `pregrado_grado` mezcla títulos de pregrado (tecnicaturas, etc.) y de grado; restar `pregrado` para aproximar sólo grado (desde 2017).
- **2020-2021** están afectados por la pandemia (caída en 2020, rebote en 2021).
- Los cortes por género, rama, región, etc. vienen **una edición por año** y no se cruzan entre sí.
- Nivel educativo de los padres (2023-2024) se publica como proporción; los conteos son `estado = calculado`.
- Errores conocidos de la fuente: ver la sección correspondiente en `docs/estructura_datos_anuarios.md` y `CUADROS_DESCARTADOS` en `src/graduados/config.py`.

## Estado de la validación (corrida actual)

- Suma de instituciones = total publicado en el **98,7 %** de las celdas comparadas; el resto son inconsistencias de la fuente (la mayor parte < 1 %, más Gran Rosario).
- Contra los CSV oficiales 2020-2022: **4.694 / 4.752** celdas idénticas, 28 son `0` vs `-`, 30 son Gran Rosario (el CSV la lista dos veces).
- Coherencia entre cuadros de una misma edición (total por institución): 3 desvíos en 2.244 comparaciones.
- Entre ediciones: 26 celdas con revisiones (de ~430 mil).
