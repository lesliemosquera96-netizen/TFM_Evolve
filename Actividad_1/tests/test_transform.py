"""Pruebas de las transformaciones con un ejemplo mínimo construido a mano."""

import pandas as pd

from src.etl import transform, validate


def _raw_ejemplo() -> pd.DataFrame:
    """Tres intervalos de un día: 23:30, 23:45 y el registro de las 00:00."""
    return pd.DataFrame({
        "date": ["01/01/2018 23:30", "01/01/2018 23:45", "01/01/2018 00:00"],
        "Usage_kWh": [3.5, 40.0, 0.0],
        "Lagging_Current_Reactive.Power_kVarh": [3.0, 5.0, 0.0],
        "Leading_Current_Reactive_Power_kVarh": [0.0, 0.0, 0.0],
        "CO2(tCO2)": [0.0, 0.0, 0.0],
        "Lagging_Current_Power_Factor": [76.0, 99.0, 0.0],
        "Leading_Current_Power_Factor": [100.0, 100.0, 0.0],
        "NSM": [84600, 85500, 0],
        "WeekStatus": ["Weekday"] * 3,
        "Day_of_week": ["Monday"] * 3,
        "Load_Type": ["Light_Load"] * 3,
    })


def test_registro_de_medianoche_pasa_al_dia_siguiente():
    silver, _ = transform.transform(_raw_ejemplo())
    ultimo = silver.iloc[-1]
    assert ultimo["ts_fin"] == pd.Timestamp("2018-01-02 00:00")
    assert ultimo["ts_inicio"] == pd.Timestamp("2018-01-01 23:45")
    assert ultimo["dia_semana"] == "Monday"


def test_lectura_con_todo_a_cero_queda_nula_y_marcada():
    silver, _ = transform.transform(_raw_ejemplo())
    ultimo = silver.iloc[-1]
    assert bool(ultimo["flag_lectura_nula"])
    assert pd.isna(ultimo["energia_activa_kwh"])


def test_co2_cero_con_consumo_alto_queda_nulo():
    silver, _ = transform.transform(_raw_ejemplo())
    fila = silver[silver["energia_activa_kwh"] == 40.0].iloc[0]
    assert bool(fila["flag_co2_incoherente"])
    assert pd.isna(fila["co2_t"])
    # Con consumo bajo, un CO2 de 0 es coherente y se conserva.
    fila_baja = silver[silver["energia_activa_kwh"] == 3.5].iloc[0]
    assert fila_baja["co2_t"] == 0


def test_validacion_supera_todas_las_reglas():
    raw = _raw_ejemplo()
    silver, _ = transform.transform(raw)
    resultado = validate.validate(silver, filas_esperadas=len(raw))
    assert resultado["cumple"].all(), resultado[~resultado["cumple"]]
