"""Transformaciones de limpieza.

Cada función corrige un problema detectado en el diagnóstico y registra cuántos
registros ha modificado. Ninguna elimina información útil sin dejar constancia.
"""

import numpy as np
import pandas as pd

from .config import (
    CO2_UMBRAL_KWH,
    COLUMN_MAP,
    DATE_FORMAT,
    DIA_SEMANA_ORDEN,
    INTERVAL,
    MEASURED_COLUMNS,
    TIPO_CARGA_ORDEN,
    TIPO_DIA_VALORES,
)


def renombrar_columnas(df: pd.DataFrame, log: list) -> pd.DataFrame:
    """Nombres en español y sin caracteres especiales, para usarlos después en SQL."""
    log.append({"paso": "renombrar_columnas", "registros_afectados": 0,
                "detalle": "11 columnas renombradas a snake_case"})
    return df.rename(columns=COLUMN_MAP)


def eliminar_duplicados(df: pd.DataFrame, log: list) -> pd.DataFrame:
    """Elimina filas idénticas. Se aplica aunque hoy no haya ninguna, como control."""
    n = int(df.duplicated().sum())
    log.append({"paso": "eliminar_duplicados", "registros_afectados": n,
                "detalle": "filas exactamente iguales"})
    return df.drop_duplicates()


def construir_marcas_temporales(df: pd.DataFrame, log: list) -> pd.DataFrame:
    """Convierte la fecha y corrige el registro de las 00:00.

    Cada fila es la energía de un intervalo de 15 minutos y la fecha indica su
    final. El registro que cierra el día (00:00) aparece con la fecha del día que
    termina, no con la del día siguiente. Por ejemplo, '01/01/2018 00:00' va
    después de '01/01/2018 23:45' y corresponde al intervalo 23:45-00:00.

    - ts_fin: final real del intervalo (se suma un día a los registros de las 00:00).
    - ts_inicio: inicio del intervalo. Con esta marca, el día de la semana, el tipo
      de día y el tipo de carga de la fuente coinciden con la fecha en todos los casos.
    """
    ts_registro = pd.to_datetime(df["fecha_registro_original"], format=DATE_FORMAT)
    es_medianoche = df["segundos_desde_medianoche"] == 0

    df = df.copy()
    df["ts_fin"] = ts_registro.where(~es_medianoche, ts_registro + pd.Timedelta(days=1))
    df["ts_inicio"] = df["ts_fin"] - pd.Timedelta(INTERVAL)

    log.append({"paso": "construir_marcas_temporales",
                "registros_afectados": int(es_medianoche.sum()),
                "detalle": "registros de las 00:00 trasladados al día siguiente"})

    # La fecha original y los segundos desde medianoche quedan recogidos en ts_fin.
    return df.drop(columns=["fecha_registro_original", "segundos_desde_medianoche"])


def tipificar_categorias(df: pd.DataFrame, log: list) -> pd.DataFrame:
    """Convierte las etiquetas en categorías con sus valores permitidos."""
    df = df.copy()
    df["tipo_carga"] = pd.Categorical(df["tipo_carga"], categories=TIPO_CARGA_ORDEN, ordered=True)
    df["tipo_dia"] = pd.Categorical(df["tipo_dia"], categories=TIPO_DIA_VALORES)
    df["dia_semana"] = pd.Categorical(df["dia_semana"], categories=DIA_SEMANA_ORDEN, ordered=True)

    no_validos = int(df[["tipo_carga", "tipo_dia", "dia_semana"]].isna().sum().sum())
    log.append({"paso": "tipificar_categorias", "registros_afectados": no_validos,
                "detalle": "etiquetas fuera de las categorías permitidas"})
    return df


def marcar_lecturas_nulas(df: pd.DataFrame, log: list) -> pd.DataFrame:
    """Intervalos con todas las medidas a 0, incluido el factor de potencia.

    Un factor de potencia de 0 sin consumo es físicamente imposible y los
    intervalos vecinos tienen consumo normal. Se interpreta como una lectura que
    no se registró: las medidas pasan a nulo y se marca la fila. No se imputa
    aquí; la decisión de interpolar corresponde a la fase de modelado.
    """
    df = df.copy()
    todas_cero = (df[MEASURED_COLUMNS] == 0).all(axis=1)
    df.loc[todas_cero, MEASURED_COLUMNS] = np.nan
    df["flag_lectura_nula"] = todas_cero

    log.append({"paso": "marcar_lecturas_nulas", "registros_afectados": int(todas_cero.sum()),
                "detalle": "medidas a nulo en intervalos sin lectura"})
    return df


def marcar_co2_incoherente(df: pd.DataFrame, log: list) -> pd.DataFrame:
    """CO2 igual a 0 cuando el consumo hace imposible ese valor redondeado.

    El CO2 de la fuente es el consumo multiplicado por un factor de emisión y
    redondeado a 0,01 t. Con más de 10,9 kWh no puede ser 0. Se deja el CO2 a nulo
    y se marca la fila; el consumo de esas filas es válido y se conserva.
    """
    df = df.copy()
    incoherente = (df["co2_t"] == 0) & (df["energia_activa_kwh"] > CO2_UMBRAL_KWH)
    df.loc[incoherente, "co2_t"] = np.nan
    df["flag_co2_incoherente"] = incoherente

    log.append({"paso": "marcar_co2_incoherente", "registros_afectados": int(incoherente.sum()),
                "detalle": "co2_t a nulo cuando vale 0 con consumo alto"})
    return df


def ordenar_columnas(df: pd.DataFrame, log: list) -> pd.DataFrame:
    """Orden cronológico y columnas agrupadas: tiempo, contexto, medidas y marcas."""
    columnas = (
        ["ts_inicio", "ts_fin", "dia_semana", "tipo_dia", "tipo_carga"]
        + MEASURED_COLUMNS
        + ["flag_lectura_nula", "flag_co2_incoherente"]
    )
    log.append({"paso": "ordenar_columnas", "registros_afectados": 0,
                "detalle": "orden por ts_inicio"})
    return df.sort_values("ts_inicio")[columnas].reset_index(drop=True)


PASOS = [
    renombrar_columnas,
    eliminar_duplicados,
    construir_marcas_temporales,
    tipificar_categorias,
    marcar_lecturas_nulas,
    marcar_co2_incoherente,
    ordenar_columnas,
]


def transform(raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Aplica todos los pasos en orden y devuelve silver y el registro de acciones."""
    log: list = []
    df = raw
    for paso in PASOS:
        df = paso(df, log)
    return df, pd.DataFrame(log)
