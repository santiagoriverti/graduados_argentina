"""Extracción de los ZIP del anuario.

Los ZIP mezclan nombres en CP437 y UTF-8; `unzip` omite archivos en silencio.
Acá se re-decodifican los nombres y se normalizan a NFC.
"""
from __future__ import annotations

import unicodedata
import zipfile
from pathlib import Path

from .config import DIR_EXTRAIDO, DIR_ZIP, EDICIONES, EXCLUIR


_ESPERADOS = set("áéíóúÁÉÍÓÚñÑüÜ")


def _puntaje(s: str) -> int:
    """Cantidad de caracteres no ASCII que no son letras del castellano (menos es mejor)."""
    return sum(1 for c in s if ord(c) > 127 and c not in _ESPERADOS)


def _nombre(info: zipfile.ZipInfo) -> str:
    fn = info.filename
    if not info.flag_bits & 0x800:  # sin flag UTF-8: zipfile lo decodificó como CP437
        raw = fn.encode("cp437")
        candidatos = [fn]
        for enc in ("utf-8", "cp850", "cp1252"):
            try:
                candidatos.append(raw.decode(enc))
            except UnicodeDecodeError:
                pass
        fn = min(candidatos, key=_puntaje)  # empate: gana el primero (orden de la lista)
    return unicodedata.normalize("NFC", fn)


def edicion_de_zip(path: Path) -> int:
    stem = unicodedata.normalize("NFC", path.stem)
    for prefijo, anio in EDICIONES.items():
        if stem.startswith(unicodedata.normalize("NFC", prefijo)):
            return anio
    raise ValueError(f"No se reconoce la edición del ZIP: {path.name}")


def extraer_todo(dir_zip: Path = DIR_ZIP, destino: Path = DIR_EXTRAIDO) -> list[Path]:
    """Extrae los libros de Excel de cada ZIP a destino/<edición>/. Devuelve las rutas."""
    excluir = {(a, unicodedata.normalize("NFC", n)) for a, n in EXCLUIR}
    salida: list[Path] = []
    for z in sorted(dir_zip.glob("*.zip")):
        ed = edicion_de_zip(z)
        with zipfile.ZipFile(z) as zf:
            for info in zf.infolist():
                if info.is_dir():
                    continue
                base = Path(_nombre(info)).name
                if base.startswith("~$") or not base.lower().endswith((".xls", ".xlsx")):
                    continue
                if (ed, base) in excluir:
                    continue
                out = destino / str(ed) / base
                out.parent.mkdir(parents=True, exist_ok=True)
                if not out.exists() or out.stat().st_size != info.file_size:
                    out.write_bytes(zf.read(info))
                salida.append(out)
    return salida
