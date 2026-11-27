# Datos

Esta carpeta contiene el fichero original de la fuente y la salida limpia (capa silver) que se usará en la actividad 2.

```
data/
├── raw/
│   └── Steel_industry_data.csv      # original de UCI, sin modificar
└── silver/
    └── consumo_planta_15min.csv     # salida del ETL
```

Ambos ficheros se incluyen en el repositorio porque la licencia de la fuente (CC BY 4.0) permite redistribuir y transformar los datos citando la fuente, y su tamaño es pequeño (2,7 MB y 3,5 MB).

## Fuente

**Steel Industry Energy Consumption.** Sathishkumar V E, Changsun Shin y Yongyun Cho. UCI Machine Learning Repository, id 851. DOI: [10.24432/C52G8C](https://doi.org/10.24432/C52G8C). Licencia [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Página del dataset: https://archive.ics.uci.edu/dataset/851/steel+industry+energy+consumption

## Cómo obtener el original

**Opción 1. Descarga automática** desde la raíz del repositorio:

```bash
python -m src.pipeline --descargar
```

Descarga el ZIP oficial de UCI, guarda `Steel_industry_data.csv` en `data/raw/` y ejecuta después el pipeline completo. Si el fichero ya existe, no se descarga de nuevo.

**Opción 2. Descarga manual:**

1. Abrir la página del dataset y pulsar **Download**.
2. Descomprimir el ZIP.
3. Copiar `Steel_industry_data.csv` en `data/raw/` sin modificarlo.

En ambos casos, el fichero utilizado en esta entrega tiene esta huella SHA-256:

```
9b1cee6f9cb9cd9df2b95814ca90a9a2ff15b7f5f1fba0fae3c643e82072eacc
```

El pipeline la muestra al ejecutarse y la guarda en `reports/01_ejecucion.json`, de modo que se puede comprobar que se trabaja con exactamente la misma muestra.

El fichero oficial usa saltos de línea de Windows (CRLF). Por este motivo, `.gitattributes` indica a Git que no los convierta: si lo hiciera, el contenido sería el mismo, pero la huella cambiaría.

## Cómo generar silver

```bash
python -m src.pipeline
```

El proceso lee `data/raw/Steel_industry_data.csv`, aplica la limpieza, valida el resultado y guarda `data/silver/consumo_planta_15min.csv`. Si alguna validación falla, no se escribe la salida. Los informes de calidad se guardan en `reports/`.

## Variables de silver

Cada fila es la medición de **toda la planta en un intervalo de 15 minutos**. La clave es `ts_inicio`, que es única. Periodo: del 1 de enero de 2018 a las 00:00 al 1 de enero de 2019 a las 00:00 (35.040 intervalos).

| Variable | Tipo | Unidad | Nulos | Descripción |
|---|---|---|---|---|
| `ts_inicio` | fecha y hora | — | No | Inicio del intervalo. Clave del registro |
| `ts_fin` | fecha y hora | — | No | Final del intervalo (`ts_inicio` + 15 min). Corresponde a la fecha original corregida |
| `dia_semana` | categoría | — | No | Día de la semana de `ts_inicio` (Monday … Sunday) |
| `tipo_dia` | categoría | — | No | Weekday o Weekend |
| `tipo_carga` | categoría ordenada | — | No | Light_Load < Medium_Load < Maximum_Load. Parece seguir un calendario de franjas horarias (ver EDA) |
| `energia_activa_kwh` | decimal | kWh | 1 | Energía activa consumida en el intervalo. Variable objetivo de la previsión |
| `reactiva_inductiva_kvarh` | decimal | kVArh | 1 | Energía reactiva inductiva (corriente en retraso) |
| `reactiva_capacitiva_kvarh` | decimal | kVArh | 1 | Energía reactiva capacitiva (corriente en adelanto) |
| `co2_t` | decimal | t CO₂ | 48 | Emisiones estimadas, redondeadas a 0,01 t. Se calculan a partir del consumo |
| `fp_inductivo_pct` | decimal | % | 1 | Factor de potencia con corriente en retraso |
| `fp_capacitivo_pct` | decimal | % | 1 | Factor de potencia con corriente en adelanto |
| `flag_lectura_nula` | entero 0/1 | — | No | 1 si el intervalo no tiene lectura (todas las medidas estaban a 0) |
| `flag_co2_incoherente` | entero 0/1 | — | No | 1 si el CO₂ original era 0 con un consumo que hace imposible ese valor |

**Importante para las siguientes fases:** `co2_t`, las energías reactivas y los factores de potencia se miden en el mismo intervalo que `energia_activa_kwh`. Para prever el consumo de un intervalo solo se pueden usar sus valores pasados.
