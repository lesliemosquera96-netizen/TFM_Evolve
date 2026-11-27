"""Validación de la salida silver.

Cada regla devuelve el valor observado y si se cumple. Si alguna falla, el
pipeline se detiene y no guarda una salida incorrecta.
"""

import numpy as np
import pandas as pd

from .config import INTERVAL, MEASURED_COLUMNS, RANGOS_VALIDOS


def _regla(nombre: str, observado, ok: bool) -> dict:
    return {"regla": nombre, "observado": observado, "cumple": bool(ok)}


def validate(silver: pd.DataFrame, filas_esperadas: int) -> pd.DataFrame:
    ts = silver["ts_inicio"]
    reglas = []

    # Registros conservados
    reglas.append(_regla("filas conservadas = filas originales sin duplicados",
                         len(silver), len(silver) == filas_esperadas))

    # Estructura temporal
    reglas.append(_regla("ts_inicio es de tipo fecha",
                         str(ts.dtype), pd.api.types.is_datetime64_any_dtype(ts)))
    reglas.append(_regla("ts_inicio sin duplicados", int(ts.duplicated().sum()), not ts.duplicated().any()))
    reglas.append(_regla("orden cronológico", bool(ts.is_monotonic_increasing), ts.is_monotonic_increasing))
    huecos = len(pd.date_range(ts.min(), ts.max(), freq=INTERVAL).difference(pd.DatetimeIndex(ts)))
    reglas.append(_regla("sin intervalos faltantes", huecos, huecos == 0))
    duracion_ok = ((silver["ts_fin"] - ts) == pd.Timedelta(INTERVAL)).all()
    reglas.append(_regla("cada intervalo dura 15 minutos", bool(duracion_ok), duracion_ok))

    # Coherencia de las etiquetas de la fuente con la marca temporal
    dia_mal = int((ts.dt.day_name() != silver["dia_semana"].astype(str)).sum())
    reglas.append(_regla("dia_semana coincide con ts_inicio", dia_mal, dia_mal == 0))
    tipo_dia_esperado = np.where(ts.dt.day_of_week >= 5, "Weekend", "Weekday")
    tipo_mal = int((tipo_dia_esperado != silver["tipo_dia"].astype(str)).sum())
    reglas.append(_regla("tipo_dia coincide con ts_inicio", tipo_mal, tipo_mal == 0))
    cat_nulas = int(silver[["dia_semana", "tipo_dia", "tipo_carga"]].isna().sum().sum())
    reglas.append(_regla("categorías sin valores fuera de catálogo", cat_nulas, cat_nulas == 0))

    # Tipos y rangos de las medidas
    no_numericas = [c for c in MEASURED_COLUMNS if not pd.api.types.is_float_dtype(silver[c])]
    reglas.append(_regla("medidas de tipo numérico", no_numericas or "todas", not no_numericas))
    fuera = 0
    for col, (minimo, maximo) in RANGOS_VALIDOS.items():
        s = silver[col].dropna()
        if minimo is not None:
            fuera += int((s < minimo).sum())
        if maximo is not None:
            fuera += int((s > maximo).sum())
    reglas.append(_regla("medidas dentro de rangos físicos", fuera, fuera == 0))

    # Los nulos solo aparecen donde la limpieza los ha introducido y marcado
    nulos_kwh = silver["energia_activa_kwh"].isna()
    reglas.append(_regla("nulos de energía solo en lecturas nulas marcadas",
                         int(nulos_kwh.sum()), (nulos_kwh == silver["flag_lectura_nula"]).all()))
    nulos_co2 = silver["co2_t"].isna()
    co2_explicado = silver["flag_lectura_nula"] | silver["flag_co2_incoherente"]
    reglas.append(_regla("nulos de CO2 solo en filas marcadas",
                         int(nulos_co2.sum()), (nulos_co2 == co2_explicado).all()))

    return pd.DataFrame(reglas)
