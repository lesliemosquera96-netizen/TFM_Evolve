"""Carga: guardado de la salida silver y de los informes de calidad."""

import json
import platform
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from .config import REPORTS_DIR, SILVER_FILE


def save_silver(silver: pd.DataFrame, path: Path = SILVER_FILE) -> Path:
    """Guarda silver en CSV.

    Se elige CSV porque se puede revisar en GitHub y cargar en cualquier motor
    SQL en la actividad 2. Las fechas se escriben en formato ISO y las marcas
    como 0/1 para evitar ambigüedades entre motores.
    """
    salida = silver.copy()
    for col in ["flag_lectura_nula", "flag_co2_incoherente"]:
        salida[col] = salida[col].astype(int)

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    salida.to_csv(path, index=False, date_format="%Y-%m-%d %H:%M:%S", lineterminator="\n")
    return path


def save_reports(tablas: dict[str, pd.DataFrame], metadatos: dict,
                 carpeta: Path = REPORTS_DIR) -> None:
    """Guarda las tablas del informe de calidad y los metadatos de la ejecución."""
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    for nombre, tabla in tablas.items():
            tabla.to_csv(carpeta / f"{nombre}.csv", lineterminator="\n")

    metadatos = {
        **metadatos,
        "fecha_ejecucion_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "python": platform.python_version(),
        "pandas": pd.__version__,
    }
    (carpeta / "01_ejecucion.json").write_text(
        json.dumps(metadatos, indent=2, ensure_ascii=False), encoding="utf-8"
    )
