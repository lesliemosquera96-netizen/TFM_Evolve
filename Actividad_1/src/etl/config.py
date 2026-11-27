"""Configuración del ETL: rutas, esquema de la fuente y reglas de dominio.

Todas las rutas se construyen a partir de la raíz del repositorio, de forma que
el pipeline funciona en cualquier ordenador sin modificar el código.
"""

from pathlib import Path

# --- Rutas -------------------------------------------------------------------
ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT_DIR / "data"
RAW_FILE = DATA_DIR / "raw" / "Steel_industry_data.csv"
SILVER_FILE = DATA_DIR / "silver" / "consumo_planta_15min.csv"
REPORTS_DIR = ROOT_DIR / "reports"

# --- Esquema de la fuente original (UCI, id 851) ------------------------------
# Columnas tal como aparecen en el CSV descargado y nombre que usaremos en silver.
COLUMN_MAP = {
    "date": "fecha_registro_original",
    "Usage_kWh": "energia_activa_kwh",
    "Lagging_Current_Reactive.Power_kVarh": "reactiva_inductiva_kvarh",
    "Leading_Current_Reactive_Power_kVarh": "reactiva_capacitiva_kvarh",
    "CO2(tCO2)": "co2_t",
    "Lagging_Current_Power_Factor": "fp_inductivo_pct",
    "Leading_Current_Power_Factor": "fp_capacitivo_pct",
    "NSM": "segundos_desde_medianoche",
    "WeekStatus": "tipo_dia",
    "Day_of_week": "dia_semana",
    "Load_Type": "tipo_carga",
}
RAW_COLUMNS = list(COLUMN_MAP)

DATE_FORMAT = "%d/%m/%Y %H:%M"
INTERVAL = "15min"

# Variables medidas en cada intervalo (no disponibles antes de que termine).
MEASURED_COLUMNS = [
    "energia_activa_kwh",
    "reactiva_inductiva_kvarh",
    "reactiva_capacitiva_kvarh",
    "co2_t",
    "fp_inductivo_pct",
    "fp_capacitivo_pct",
]

# --- Categorías ---------------------------------------------------------------
TIPO_CARGA_ORDEN = ["Light_Load", "Medium_Load", "Maximum_Load"]
TIPO_DIA_VALORES = ["Weekday", "Weekend"]
DIA_SEMANA_ORDEN = [
    "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday",
]

# --- Reglas de dominio --------------------------------------------------------
# Rangos físicamente posibles. Un valor fuera de rango es un error; un valor
# dentro de rango pero poco habitual se conserva.
RANGOS_VALIDOS = {
    "energia_activa_kwh": (0, None),
    "reactiva_inductiva_kvarh": (0, None),
    "reactiva_capacitiva_kvarh": (0, None),
    "co2_t": (0, None),
    "fp_inductivo_pct": (0, 100),
    "fp_capacitivo_pct": (0, 100),
}

# El CO2 de la fuente se calcula a partir del consumo con un factor de emisión
# fijo y se redondea a 0,01 t. Si el consumo supera este umbral, el CO2
# redondeado no puede ser 0 (0,005 t / ~0,00046 t/kWh ≈ 10,9 kWh).
CO2_UMBRAL_KWH = 10.9
