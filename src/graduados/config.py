"""Rutas y metadatos de las ediciones del anuario."""
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
DIR_ZIP = RAIZ / "datos"
DIR_EXTRAIDO = RAIZ / "data" / "extraido"
DIR_PROCESADO = RAIZ / "data" / "procesado"

# Nombre del ZIP (sin extensión, prefijo) -> año de la edición
EDICIONES = {
    "anuario_2014": 2014,
    "anuario_2015": 2015,
    "anuario_2016": 2016,
    "anuario_2017_2": 2017,
    "anuario_2018_1": 2018,
    "Anuario_Estadísticas_Universitarias_2019": 2019,
    "anuario_2020": 2020,
    "anuario_2021": 2021,
    "anuario_2022_0": 2022,
    "rv_anuario_finales_todos": 2023,
    "adelanto_anuario_24_14-08": 2024,
}

# Archivos dentro de los ZIP que se descartan (duplicados o mal nombrados).
# Se comparan contra el nombre de archivo normalizado (NFC).
EXCLUIR = [
    # 2015: "3.1/3.2 - pregado-grado" son otra versión de los cuadros 2.1/2.2, no posgrado.
    (2015, "3.1 - pregado-grado - estatal.xlsx"),
    (2015, "3.2 - pregado-grado - privada - nuevo.xlsx"),
    # 2016: copia del mismo libro (sólo difiere la precisión de la tasa).
    (2016, "Cuadros_pregrado_grado_estatal_2016(1).xlsx"),
    (2016, "1.2 Indicadores 2016.xls"),
    # 2021: copia idéntica.
    (2021, "3.2 Posgrado Gestión Privada 2021 - copia.xlsx"),
]


# Cuadros con errores verificados en la fuente: se descartan al normalizar.
# (edicion, capitulo, tipo, sectores, motivo)
CUADROS_DESCARTADOS = [
    (2018, "3", "modalidad", ("privado", "extranjero", "internacional"),
     "C 3.2.13 de la edición 2018 repite los valores de 2017 (45/45 instituciones idénticas) "
     "aunque el título dice Año 2018; el dato 2017 ya viene de la edición 2017."),
]

