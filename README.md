# Proyecto transversal – Máster de Data Science e IA (Evolve, 2026–2027)

Repositorio del proyecto transversal, que constituye nuestro Trabajo Final de Máster. El proyecto se desarrolla de forma incremental a lo largo de las actividades 0 a 8, desde la definición de la idea de producto hasta una solución ejecutable, evaluada y desplegable.

## Estado del proyecto

**Idea candidata: optimización energética industrial.** A partir del feedback de la actividad 0, trabajamos con la idea de prever el consumo de energía de una planta industrial y mostrarlo en un panel para el personal de operaciones. En la actividad 1 hemos confirmado el acceso a los datos, su calidad y su viabilidad para este uso. La elección definitiva se registrará antes de la actividad 2.

## Equipo

| Integrante | Usuario de GitHub |
|---|---|
| Leslie Mosquera | [@lesliemosquera96-netizen](https://github.com/lesliemosquera96-netizen) |
| Carlos | [@hijonario](https://github.com/hijonario) |
| Antonio | [@AntorioH](https://github.com/AntorioH) |

## Entregas

| Actividad | Documento | Estado |
|---|---|---|
| 0. Equipos, ideas de producto y repositorio | [00_ideas.md](docs/entregas/00_ideas.md) | Entregada |
| 1. Python: fuentes de datos, EDA y limpieza | [01_python.md](docs/entregas/01_python.md) | Entregada |
| 2. SQL: modelo de datos y capa gold | — | Pendiente |
| 3. Estadística: de los datos a una decisión | — | Pendiente |
| 4. Machine Learning: diseño y validación del experimento | — | Pendiente |
| 5. Visualización de datos orientada al usuario | — | Pendiente |
| 6. Integración de LLMs en la interfaz de producto | — | Pendiente |
| 7. MLOps: del prototipo a una versión desplegable | — | Pendiente |
| 8. Big Data y Cloud | — | Pendiente |

### Actividad 1: enlaces rápidos

- [Documento de la entrega](docs/entregas/01_python.md)
- [ETL modular](https://github.com/lesliemosquera96-netizen/TFM_Evolve/tree/main/Actividad_1/src/etl) y [pipeline](https://github.com/lesliemosquera96-netizen/TFM_Evolve/tree/main/Actividad_1/src)
- [Notebook de EDA]((https://github.com/lesliemosquera96-netizen/TFM_Evolve/tree/main/Actividad_1/notebooks)](https://github.com/lesliemosquera96-netizen/TFM_Evolve/tree/main/Actividad_1/notebooks))
- [Datos: obtención, variables y salida silver](https://github.com/lesliemosquera96-netizen/TFM_Evolve/tree/main/Actividad_1/data)
- [Informes de calidad (antes/después, acciones y validación)](https://github.com/lesliemosquera96-netizen/TFM_Evolve/tree/main/Actividad_1/reports)
- [Pruebas](https://github.com/lesliemosquera96-netizen/TFM_Evolve/tree/main/Actividad_1/tests) y [dependencias](https://github.com/lesliemosquera96-netizen/TFM_Evolve/blob/main/Actividad_1/requirements.txt)

## Estructura del repositorio

```
.
├── README.md
├── requirements.txt
├── .gitignore
├── data/
│   ├── README.md
│   ├── raw/          # original de UCI, sin modificar
│   └── silver/       # salida limpia del ETL
├── docs/
│   └── entregas/     # un documento por actividad
├── notebooks/        # EDA
├── reports/          # informes de calidad y figuras
├── src/
│   ├── pipeline.py   # punto de entrada del ETL
│   └── etl/          # extract, diagnose, transform, validate, load
└── tests/
```

Las carpetas `sql/`, `app/`, `infra/` y `alternativas/` se incorporarán en las siguientes actividades.

## Instrucciones de ejecución

Requisitos: Python 3.10 o superior. Desde la raíz del repositorio:

```bash
python -m venv .venv
source .venv/bin/activate          # en Windows: .venv\Scripts\activate
pip install -r requirements.txt

python -m src.pipeline             # genera data/silver/ y reports/
python -m pytest                   # ejecuta las pruebas
```

Si `data/raw/Steel_industry_data.csv` no existe, `python -m src.pipeline --descargar` lo descarga desde UCI. Para ver el EDA, abre `notebooks/01_eda.ipynb` en VS Code o Jupyter y ejecuta todas las celdas en orden.

## Fuente de datos

Sathishkumar V E, Shin C. y Cho Y. *Steel Industry Energy Consumption*. UCI Machine Learning Repository. DOI [10.24432/C52G8C](https://doi.org/10.24432/C52G8C). Licencia CC BY 4.0.
