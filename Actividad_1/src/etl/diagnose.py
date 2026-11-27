"""Diagnóstico de calidad.

Las mismas comprobaciones se aplican a los datos originales y a la salida silver,
lo que permite construir la comparación antes/después.
"""

import pandas as pd

from .config import (
    CO2_UMBRAL_KWH,
    COLUMN_MAP,
    DATE_FORMAT,
    INTERVAL,
    MEASURED_COLUMNS,
    RANGOS_VALIDOS,
)


def _fuera_de_rango(df: pd.DataFrame) -> int:
    total = 0
    for col, (minimo, maximo) in RANGOS_VALIDOS.items():
        serie = df[col].dropna()
        if minimo is not None:
            total += int((serie < minimo).sum())
        if maximo is not None:
            total += int((serie > maximo).sum())
    return total


def diagnose(df: pd.DataFrame, ts: pd.Series) -> dict:
    """Calcula los indicadores de calidad.

    df: datos con los nombres de columna de silver.
    ts: marca temporal que identifica cada registro.
    """
    medidas = df[MEASURED_COLUMNS]
    rango_completo = pd.date_range(ts.min(), ts.max(), freq=INTERVAL)

    return {
        "filas": len(df),
        "columnas": df.shape[1],
        "valores_nulos": int(df.isna().sum().sum()),
        "filas_duplicadas": int(df.duplicated().sum()),
        "marcas_temporales_duplicadas": int(ts.duplicated().sum()),
        "registros_fuera_de_orden": int((ts.diff() < pd.Timedelta(0)).sum()),
        "intervalos_faltantes": len(rango_completo.difference(pd.DatetimeIndex(ts))),
        "valores_fuera_de_rango": _fuera_de_rango(df),
        "lecturas_con_todas_las_medidas_a_cero": int((medidas.fillna(1) == 0).all(axis=1).sum()),
        "co2_cero_con_consumo_alto": int(
            ((df["co2_t"] == 0) & (df["energia_activa_kwh"] > CO2_UMBRAL_KWH)).sum()
        ),
    }


def diagnose_raw(raw: pd.DataFrame) -> dict:
    """Diagnóstico del fichero original, interpretando la fecha tal como aparece."""
    df = raw.rename(columns=COLUMN_MAP)
    ts = pd.to_datetime(df["fecha_registro_original"], format=DATE_FORMAT)
    return diagnose(df, ts)


def diagnose_silver(silver: pd.DataFrame) -> dict:
    """Diagnóstico de la salida silver, usando el inicio de cada intervalo."""
    return diagnose(silver, silver["ts_inicio"])


def comparar(antes: dict, despues: dict) -> pd.DataFrame:
    """Tabla antes/después con los mismos indicadores."""
    tabla = pd.DataFrame({"original": antes, "silver": despues})
    tabla.index.name = "indicador"
    return tabla
