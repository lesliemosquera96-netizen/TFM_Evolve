"""Extracción: descarga y lectura del fichero original sin modificarlo."""

import hashlib
import io
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

from .config import RAW_COLUMNS, RAW_FILE

# ZIP oficial del dataset en el UCI Machine Learning Repository (id 851).
UCI_ZIP_URL = (
    "https://archive.ics.uci.edu/static/public/851/"
    "steel+industry+energy+consumption.zip"
)
NOMBRE_EN_ZIP = "Steel_industry_data.csv"


def sha256(path: Path) -> str:
    """Devuelve la huella SHA-256 del fichero para comprobar que es el mismo original."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def download_raw(url: str = UCI_ZIP_URL, destino: Path = RAW_FILE) -> Path:
    """Descarga el ZIP oficial y guarda el CSV en data/raw/ sin modificarlo.

    Si el fichero ya existe, no se vuelve a descargar.
    """
    destino = Path(destino)
    if destino.exists():
        print(f"[extract] Ya existe {destino.name}; no se descarga de nuevo.")
        return destino

    print(f"[extract] Descargando {url}")
    with urllib.request.urlopen(url, timeout=60) as resp:
        contenido = resp.read()

    with zipfile.ZipFile(io.BytesIO(contenido)) as z:
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_bytes(z.read(NOMBRE_EN_ZIP))

    print(f"[extract] Guardado en {destino}")
    return destino


def load_raw(path: Path = RAW_FILE) -> pd.DataFrame:
    """Lee el CSV original de UCI.

    - utf-8-sig elimina la marca BOM que el fichero tiene al inicio.
    - La fecha se lee como texto: su conversión es una transformación documentada.
    - Se comprueba que las columnas coinciden con el esquema esperado.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(
            f"No se encuentra {path}. Ejecuta 'python -m src.pipeline --descargar' "
            "o consulta data/README.md."
        )

    df = pd.read_csv(path, encoding="utf-8-sig", dtype={"date": str})

    faltan = set(RAW_COLUMNS) - set(df.columns)
    sobran = set(df.columns) - set(RAW_COLUMNS)
    if faltan or sobran:
        raise ValueError(f"Esquema inesperado. Faltan: {faltan}. Sobran: {sobran}.")

    return df[RAW_COLUMNS]
