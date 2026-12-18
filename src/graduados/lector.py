"""Lector genérico de cuadros de presentación del anuario.

Una hoja puede contener uno o varios cuadros apilados. Cada cuadro tiene:
  - una fila de título ("Cuadro 2.1.4 - Egresados de ...")
  - 1 a 3 filas de encabezado (con celdas combinadas -> NaN a la derecha)
  - un bloque de datos con etiqueta de fila (institución, rama, región...)
  - notas al pie ("Nota", "(1) ...", "Fuente: ...")

`leer_hoja` devuelve una lista de `Cuadro`, cada uno con su bloque en formato
largo: fila, etiqueta, h1, h2, h3, valor, estado.
"""
from __future__ import annotations

import re
import warnings
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore", category=UserWarning, module="openpyxl")

# "Cuadro 2.1.4 -", "Cuadro C 2.1.9", "Cuadro 3.2.1.a.", "2.1.3 - Egresados" (2018)
RE_TITULO = re.compile(
    r"^\s*(?:Cuadro\s*C?\s*\.?\s*|C\s*)?(\d+\.\d+(?:\.\d+)+(?:\s*\.?\s*[a-z]\b)?)\s*[\.\-–]*\s*(.*)$",
    re.S,
)
RE_NOTA = re.compile(r"^\s*(Notas?\b\s*:?|Fuente\b|\(\d+\)|Debido al contexto|\*\s|Sin información|Por lo tanto)", re.I)
RE_LLAMADA = re.compile(r"\s*\(\d+\)")

SIGNOS = {
    "-": "no_corresponde",
    "–": "no_corresponde",
    "…": "no_declarado",
    "...": "no_declarado",
    "*": "en_validacion",
    "///": "no_calculable",
    "ndi": "no_disponible",
    "s/d": "no_disponible",
    "": "vacio",
}


@dataclass
class Cuadro:
    hoja: str
    numero: str          # "2.1.4", "3.2.1.a"
    titulo: str          # texto del título sin el número
    datos: pd.DataFrame  # formato largo
    notas: list[str] = field(default_factory=list)


def limpiar_etiqueta(x) -> str:
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return ""
    s = str(x).replace("\n", " ")
    s = RE_LLAMADA.sub("", s)
    return re.sub(r"\s+", " ", s).strip()


def parsear_valor(v):
    """Devuelve (valor_float | NaN, estado)."""
    if v is None:
        return np.nan, "vacio"
    if isinstance(v, (int, float, np.integer, np.floating)) and not isinstance(v, bool):
        if np.isnan(v):
            return np.nan, "vacio"
        return float(v), "ok"
    s = str(v).strip()
    k = s.lower()
    if k in SIGNOS:
        return np.nan, SIGNOS[k]
    s2 = s.replace("%", "").replace(" ", "")
    if re.fullmatch(r"-?\d+(\.\d{3})*,\d+", s2):  # 1.234,5
        s2 = s2.replace(".", "").replace(",", ".")
    elif re.fullmatch(r"-?\d+,\d+", s2):
        s2 = s2.replace(",", ".")
    try:
        return float(s2), "ok"
    except ValueError:
        return np.nan, "texto"


def _es_titulo(v) -> re.Match | None:
    if not isinstance(v, str):
        return None
    s = v.strip()
    if not (s.lower().startswith(("cuadro", "c ")) or re.match(r"^\d+\.\d+\.\d+", s)):
        return None
    m = RE_TITULO.match(s)
    if m and len(m.group(2)) > 10:
        return m
    return None


def _es_anio(v) -> bool:
    if isinstance(v, str):
        v = v.strip().lstrip("_")
        if not re.fullmatch(r"\d{4}(\.0)?", v):
            return False
        v = float(v)
    return isinstance(v, (int, float, np.integer, np.floating)) and not np.isnan(v) and 1990 <= v <= 2030 and float(v).is_integer()


def _fila_es_datos(row: list, col_lab: int) -> bool:
    """Una fila es de datos si tiene al menos un número que no sea un año (o etiqueta 'Total')."""
    lab = limpiar_etiqueta(row[col_lab]) if col_lab < len(row) else ""
    nums = [v for i, v in enumerate(row) if i != col_lab and isinstance(v, (int, float, np.integer, np.floating))
            and not (isinstance(v, float) and np.isnan(v))]
    if lab.lower().startswith("total") and nums:
        return True
    return any(not _es_anio(v) for v in nums)


def leer_hoja(df: pd.DataFrame, hoja: str) -> list[Cuadro]:
    """Separa la hoja en cuadros y convierte cada uno a formato largo."""
    df = df.copy()
    df.columns = range(df.shape[1])
    n = len(df)
    vals = df.values.tolist()

    ncol = df.shape[1]
    # 1) filas de título. Puede haber varios títulos en la misma fila (cuadros lado a lado).
    filas_tit: list[tuple[int, list[tuple[int, re.Match]]]] = []
    for i in range(n):
        enc = [(j, m) for j, v in enumerate(vals[i]) if (m := _es_titulo(v))]
        if enc:
            filas_tit.append((i, enc))
    if not filas_tit:
        return []

    cuadros = []
    for k, (ti, enc) in enumerate(filas_tit):
        fin = filas_tit[k + 1][0] if k + 1 < len(filas_tit) else n
        for h, (tj, m) in enumerate(enc):
            c0 = 0 if h == 0 else tj - 1 if enc[h - 1][0] < tj - 1 else tj
            c1 = enc[h + 1][0] - 1 if h + 1 < len(enc) else ncol
            numero = re.sub(r"[\s\.]+", ".", m.group(1)).strip(".")
            titulo = re.sub(r"\s+", " ", m.group(2)).strip()
            # El título a veces continúa en la fila siguiente (2018)
            if ti + 1 < fin:
                nxt = vals[ti + 1][tj]
                if isinstance(nxt, str) and nxt.strip().startswith(("Instituciones", "Período", "Año")) and len(nxt) > 25:
                    titulo += " " + nxt.strip()
            bloque = [r[c0:c1] for r in vals[ti + 1: fin]]
            c = _parsear_bloque(bloque, ti + 1, hoja, numero, titulo)
            if c is not None:
                cuadros.append(c)
    return cuadros


def _parsear_bloque(bloque: list[list], offset: int, hoja: str, numero: str, titulo: str) -> Cuadro | None:
    if not bloque:
        return None
    ncol = max(len(r) for r in bloque)
    bloque = [list(r) + [np.nan] * (ncol - len(r)) for r in bloque]

    # columna de etiquetas: la primera columna con texto en la mayoría de las filas
    cuenta = {}
    for r in bloque:
        for j, v in enumerate(r[:4]):
            if isinstance(v, str) and v.strip():
                cuenta[j] = cuenta.get(j, 0) + 1
                break
    col_lab = min(cuenta, key=lambda j: (-cuenta[j], j)) if cuenta else 1

    # primera fila de datos
    i0 = next((i for i, r in enumerate(bloque) if _fila_es_datos(r, col_lab)), None)
    if i0 is None:
        return None
    hdr_rows = [r for r in bloque[:i0] if any(not _vacio(v) for j, v in enumerate(r) if j != col_lab)]
    # Filas con un único texto largo son continuación del título (2016: "...gestión estatal. Año 2016.")
    resto_tit = []
    for r in list(hdr_rows):
        llenas = [v for v in r if not _vacio(v)]
        if len(llenas) == 1 and isinstance(llenas[0], str) and len(llenas[0].strip()) > 25:
            resto_tit.append(llenas[0].strip())
            hdr_rows.remove(r)
    if resto_tit:
        titulo = (titulo + " " + " ".join(resto_tit)).strip()
    hdr_rows = hdr_rows[-3:]

    # columnas válidas: se corta en la primera columna vacía seguida de una tabla
    # auxiliar con etiquetas de texto (hay hojas con planillas de trabajo al costado).
    filas_datos = [r for r in bloque[i0:] if not (isinstance(r[col_lab], str) and RE_NOTA.match(r[col_lab]))]
    vacia = [all(_vacio(r[j]) for r in hdr_rows + filas_datos) for j in range(ncol)]
    corte = ncol
    for j in range(col_lab + 1, ncol - 1):
        if vacia[j] and not vacia[j + 1]:
            textos = sum(isinstance(r[j + 1], str) and not re.fullmatch(r"[\-–…\*/\.\s]*|NDI", r[j + 1].strip())
                         for r in filas_datos)
            if textos > 0.5 * max(1, len(filas_datos)):
                corte = j
                break

    # encabezados por columna: los niveles superiores se rellenan hacia la derecha
    # (celdas combinadas). Las columnas vacías separadoras no cortan el relleno.
    niveles = []
    for nivel, r in enumerate(hdr_rows):
        fila = []
        ultimo = ""
        for j in range(ncol):
            v = r[j]
            s = _txt_hdr(v)
            if j == col_lab or j >= corte or vacia[j]:
                fila.append("")
                continue
            if s:
                ultimo = s
            elif nivel < len(hdr_rows) - 1:
                s = ultimo  # ffill sólo en niveles superiores
            fila.append(s)
        niveles.append(fila)
    while len(niveles) < 3:
        niveles.insert(0, [""] * ncol)

    # filas de datos hasta notas
    registros = []
    notas = []
    en_notas = False
    vacias = 0
    for i in range(i0, len(bloque)):
        r = bloque[i]
        lab_raw = r[col_lab]
        lab = limpiar_etiqueta(lab_raw)
        resto = [v for j, v in enumerate(r) if j != col_lab and not _vacio(v)]
        es_nota = isinstance(lab_raw, str) and RE_NOTA.match(lab_raw) and len(resto) <= 1
        if en_notas or es_nota or (len(lab) > 70 and len(resto) <= 1):
            en_notas = True
            txt = " ".join(str(v).strip() for v in r if isinstance(v, str) and v.strip())
            if txt:
                notas.append(txt)
            continue
        if not lab and not resto:
            vacias += 1
            if vacias >= 3 and registros:
                en_notas = True
            continue
        vacias = 0
        for j in range(min(ncol, corte)):
            if j == col_lab or vacia[j]:
                continue
            h = (niveles[-3][j], niveles[-2][j], niveles[-1][j])
            if not any(h):
                continue
            v, est = parsear_valor(r[j])
            if est == "vacio" and not any(not _vacio(x) for x in resto):
                continue
            registros.append((offset + i, lab, h[0], h[1], h[2], v, est))
    if not registros:
        return None
    datos = pd.DataFrame(registros, columns=["fila", "etiqueta", "h1", "h2", "h3", "valor", "estado"])
    return Cuadro(hoja=hoja, numero=numero, titulo=titulo, datos=datos, notas=notas)


def _vacio(v) -> bool:
    return v is None or (isinstance(v, float) and np.isnan(v)) or (isinstance(v, str) and not v.strip())


def _txt_hdr(v) -> str:
    if _vacio(v):
        return ""
    if _es_anio(v):
        return str(int(float(str(v).strip().lstrip("_"))))
    return re.sub(r"\s+", " ", RE_LLAMADA.sub("", str(v))).strip()


def leer_libro(path) -> list[Cuadro]:
    xl = pd.ExcelFile(path)
    out = []
    for sh in xl.sheet_names:
        try:
            df = xl.parse(sh, header=None)
        except Exception:  # hojas de gráficos u objetos no legibles
            continue
        if df.empty:
            continue
        out.extend(leer_hoja(df, sh))
    return out
