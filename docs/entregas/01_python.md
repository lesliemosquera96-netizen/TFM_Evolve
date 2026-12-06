# Actividad 1. Python: fuentes de datos, EDA y limpieza

**Idea candidata:** Sistema de IA para optimización energética y mantenimiento predictivo industrial (idea 3 de la [actividad 0](https://github.com/lesliemosquera96-netizen/TFM_Evolve/blob/main/docs/entregas/00_ideas.md)).
**Evidencias:** [ETL en `src/`](https://github.com/lesliemosquera96-netizen/TFM_Evolve/tree/main/Actividad_1/src) · [notebook de EDA](https://github.com/lesliemosquera96-netizen/TFM_Evolve/blob/main/Actividad_1/notebooks/01_eda.ipynb) · [instrucciones de datos](https://github.com/lesliemosquera96-netizen/TFM_Evolve/blob/main/Actividad_1/data/README.md) · [informes de calidad](https://github.com/lesliemosquera96-netizen/TFM_Evolve/tree/main/Actividad_1/reports)

---

## 1. Idea candidata y alcance de esta actividad

Elegimos como candidata la idea de energía industrial. Esta decisión se tomó a partir del feedback de la actividad 0, por tres motivos: la fuente pública ya está identificada, sus condiciones de uso permiten trabajar y publicar los datos, y un integrante del equipo tiene experiencia en el sector para valorar los resultados.

Siguiendo ese feedback, acotamos el MVP a **prever el consumo de energía activa de la planta con un horizonte concreto**, y mostrarlo en un panel que revise una persona de operaciones. La previsión se comparará con el consumo del mismo periodo del día o de la semana anterior. Las anomalías del consumo agregado se tratarán como señales para investigar, no como la identificación de una máquina averiada. El asistente documental queda aplazado hasta confirmar los manuales.

En esta actividad comprobamos si los datos permiten construir esa previsión: qué representan, qué calidad tienen y qué información estará disponible en el momento de prever.

## 2. Qué datos necesitamos y para qué

| Información necesaria | Variable | Uso en el producto | Estado |
|---|---|---|---|
| Consumo de energía de la planta por intervalo | `energia_activa_kwh` | Variable que se quiere prever | **Obtenida** |
| Momento de cada medición | `ts_inicio`, `ts_fin` | Ordenar la serie, construir el calendario y separar pasado y futuro | **Obtenida** (tras corregirla) |
| Calendario de actividad | `dia_semana`, `tipo_dia`, `tipo_carga` | Variables conocidas de antemano para la previsión | **Obtenida** |
| Energía reactiva y factor de potencia | `reactiva_*_kvarh`, `fp_*_pct` | Señales de ineficiencia para el panel y, con retraso, variables de la previsión | **Obtenida** |
| Emisiones | `co2_t` | Expresar el consumo en emisiones | **Obtenida**, pero se calcula a partir del consumo |
| Precio de la electricidad por franja | — | Traducir el error de previsión y las anomalías a euros | **Pendiente.** No es necesaria para el MVP |
| Manuales de mantenimiento | — | Asistente documental | **Aplazada**, según el feedback |
| Datos de una planta real | — | Validar el producto fuera del dataset público | **Hipótesis**, sin contacto confirmado |

## 3. Ficha de la fuente

### Steel Industry Energy Consumption (UCI Machine Learning Repository)

**Origen y acceso.**

| Campo | Detalle |
|---|---|
| Responsable | Sathishkumar V E (Sunchon National University), Changsun Shin y Yongyun Cho. Publicado en el UCI Machine Learning Repository |
| Referencia | [archive.ics.uci.edu/dataset/851](https://archive.ics.uci.edu/dataset/851/steel+industry+energy+consumption) · DOI [10.24432/C52G8C](https://doi.org/10.24432/C52G8C) |
| Procedencia de los datos | Planta de DAEWOO Steel Co. Ltd en Gwangyang (Corea del Sur), registrados mediante un sistema de medición IoT |
| Método de obtención | Descarga del ZIP oficial, manual o con `python -m src.pipeline --descargar` (ver [data/README.md](https://github.com/lesliemosquera96-netizen/TFM_Evolve/blob/main/README.md)) |
| Requisitos de acceso | Ninguno: descarga pública sin registro |
| Formato | CSV con codificación UTF-8 con BOM y saltos de línea de Windows (CRLF), 2,7 MB |
| Fecha de acceso | 23/11/2026 |
| Control de versión | Huella SHA-256 `9b1cee6f…82072eacc`, registrada en `reports/01_ejecucion.json` |

**Condiciones de uso.** La página del dataset indica una licencia [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). Esta licencia permite usar, transformar y redistribuir los datos, también publicando muestras, siempre que se cite la fuente y se indiquen los cambios realizados. Por este motivo, el original y la salida silver se incluyen en el repositorio, con la cita en `data/README.md` y los cambios documentados en este informe.

**Protección y privacidad.** Los datos son mediciones eléctricas agregadas de una instalación industrial. No contienen información personal ni identificadores de personas, por lo que no es necesario excluir campos. Tampoco hay credenciales: la descarga no requiere claves. Si en el futuro se incorporan datos de una empresa, serán confidenciales y se mantendrán fuera del repositorio.

**Frecuencia y cobertura.**

- **Generación:** un registro cada 15 minutos.
- **Periodo:** un año completo, del 1 de enero de 2018 al 1 de enero de 2019 (35.040 intervalos, sin huecos tras la corrección).
- **Cobertura:** una única planta siderúrgica en Corea del Sur.
- **Actualización de la fuente:** es un dataset histórico cerrado; no se actualiza.
- **Retraso:** en una planta real, el contador ofrecería cada medición al terminar el intervalo. En esta fuente, todo el periodo está disponible de antemano, así que el pipeline deberá simular la llegada de los datos respetando el orden temporal.
- **Adecuación al producto:** una resolución de 15 minutos es suficiente para prever el consumo del día siguiente por franjas y para detectar comportamientos anómalos en el mismo día. Un solo año permite observar la estacionalidad semanal y algunos festivos, pero no comparar el mismo mes entre años.

**Granularidad y variables.** Cada fila representa **la energía consumida por toda la planta en un intervalo de 15 minutos**. No hay medidas por máquina ni por línea de producción. El registro se identifica de forma única por su marca temporal (`ts_inicio` en silver). La tabla completa de variables, tipos y unidades está en [data/README.md](https://github.com/lesliemosquera96-netizen/TFM_Evolve/blob/main/Actividad_1/data/README.md).

| Variable original | Variable en silver | Tipo | Unidad |
|---|---|---|---|
| `date` | `ts_inicio`, `ts_fin` | fecha y hora | — |
| `Usage_kWh` | `energia_activa_kwh` | decimal | kWh |
| `Lagging_Current_Reactive.Power_kVarh` | `reactiva_inductiva_kvarh` | decimal | kVArh |
| `Leading_Current_Reactive_Power_kVarh` | `reactiva_capacitiva_kvarh` | decimal | kVArh |
| `CO2(tCO2)` | `co2_t` | decimal | t CO₂ |
| `Lagging_Current_Power_Factor` | `fp_inductivo_pct` | decimal | % |
| `Leading_Current_Power_Factor` | `fp_capacitivo_pct` | decimal | % |
| `NSM` | — (incluida en `ts_fin`) | entero | segundos |
| `WeekStatus`, `Day_of_week`, `Load_Type` | `tipo_dia`, `dia_semana`, `tipo_carga` | categoría | — |

Solo se utiliza esta fuente, por lo que no hay que combinar niveles de detalle distintos.

## 4. EDA e inspección de calidad

El análisis completo, con el código y sus resultados, está en el [notebook de EDA](https://github.com/lesliemosquera96-netizen/TFM_Evolve/blob/main/Actividad_1/notebooks/01_eda.ipynb). Se trabajó con la muestra completa: 35.040 filas y 11 columnas.

### 4.1 Controles aplicados

| Control | Resultado en el original | Interpretación |
|---|---|---|
| Valores nulos | 0 | Sin incidencias |
| Filas duplicadas | 0 | Sin incidencias |
| Marcas temporales duplicadas | 0 | Sin incidencias |
| Intervalos faltantes | 0 | La serie está completa |
| Valores fuera de rango físico | 0 | Energías ≥ 0 y factores de potencia entre 0 y 100 % |
| Registros fuera de orden | **365** | Error de formato en las 00:00 (4.2) |
| Intervalos con todas las medidas a 0 | **1** | Error de registro (4.3) |
| CO₂ = 0 con consumo > 10,9 kWh | **47** | Error de registro (4.4) |

### 4.2 Registro de las 00:00

Cada fecha marca el **final** de un intervalo de 15 minutos. El registro de las 00:00 aparece en el fichero después de las 23:45 del mismo día, es decir, cierra el día anterior pero conserva su fecha. Su consumo se parece mucho más al de las 23:45 de ese día (diferencia media de 1,25 kWh) que al de las 00:15 de la misma fecha (4,15 kWh), lo que confirma esta interpretación.

Esta corrección es importante para el producto: sin ella, el último intervalo de cada día se asignaría al día equivocado, y una previsión por días mezclaría información de dos jornadas.

### 4.3 Lectura nula

El intervalo del 7 de noviembre de 23:45 a 00:00 tiene todas las medidas a 0, incluidos los factores de potencia, mientras que los intervalos vecinos consumen unos 3,6 kWh. Un factor de potencia de 0 sin consumo no tiene sentido físico. Por lo tanto, es un error de registro y no un valor poco habitual.

### 4.4 Coherencia entre variables

El CO₂ coincide con el consumo multiplicado por un factor de emisión fijo (unos 0,00046 t/kWh) y redondeado a 0,01 t en el 99,87 % de las filas. Las 47 filas que no cumplen esta relación son del 2 de enero de 2018 y tienen CO₂ igual a 0 con consumos de hasta 147 kWh. El factor de potencia también se puede recalcular exactamente con la energía activa y reactiva del mismo intervalo.

Por lo tanto, el CO₂, la energía reactiva y el factor de potencia **se conocen al mismo tiempo que el consumo**. Para prever el consumo de un intervalo, estas variables solo se podrán usar con retraso. Este es el riesgo de ventaja artificial que señaló el profesor.

### 4.5 Variables principales

![Distribución de la energía activa](https://github.com/lesliemosquera96-netizen/TFM_Evolve/blob/main/Actividad_1/reports/figuras/01_distribucion_energia.png)

La energía activa tiene **dos estados claros**: la planta en reposo, alrededor de 3–4 kWh por intervalo, y la planta produciendo, entre 30 y 100 kWh. Por este motivo la mediana (4,6 kWh) es muy inferior a la media (27,4 kWh). El tipo de carga separa bien estos estados. Los consumos altos, de hasta 157 kWh, aparecen en periodos de producción y son coherentes, así que se conservan.

![Perfil diario y evolución anual](https://github.com/lesliemosquera96-netizen/TFM_Evolve/blob/main/Actividad_1/reports/figuras/02_perfil_y_evolucion.png)

En los días laborables la actividad se organiza en tres bloques (8:00–12:00, 13:00–17:30 y 18:00–21:00). En fin de semana se repiten los dos primeros con un consumo de aproximadamente un tercio. Los días con menor consumo coinciden con festivos y paradas, como Chuseok (23 al 26 de septiembre) y principios de agosto. Son valores poco habituales pero válidos, y se conservan.

El tipo de carga muestra un patrón muy regular: siempre es ligera entre las 23:00 y las 9:00, y también durante 62 días completos que corresponden a domingos, algunos sábados y festivos. En el resto, el reparto entre carga media y máxima depende de la hora y de la estación. Esto sugiere que `tipo_carga` **sigue un calendario de franjas horarias**, como las tarifas eléctricas por periodos, y no se calcula a partir del consumo. Si se confirma, será una variable conocida de antemano y útil para prever.

![Factor de potencia inductivo](https://github.com/lesliemosquera96-netizen/TFM_Evolve/blob/main/Actividad_1/reports/figuras/03_factor_potencia.png)

El 54,8 % de los intervalos tiene un factor de potencia inductivo por debajo del 90 %. Este valor bajo se concentra en los periodos de reposo (70 % de media en carga ligera, frente al 91–93 % en carga media y máxima). Es el tipo de comportamiento que el panel podría señalar como algo a revisar.

## 5. Decisiones de limpieza

| Problema | Tipo | Decisión | Motivo |
|---|---|---|---|
| Registros de las 00:00 con la fecha del día anterior (365) | Error de formato | Crear `ts_fin` (se suma un día) y `ts_inicio` (inicio del intervalo) | Asignar cada intervalo al día correcto. Con `ts_inicio`, las etiquetas de día coinciden en todas las filas |
| Intervalo con todas las medidas a 0 (1) | Error de registro | Medidas a nulo y `flag_lectura_nula = 1` | Un valor imposible no debe tratarse como consumo real. No se imputa en silver: la interpolación se decidirá en la fase de modelado, usando solo datos de entrenamiento |
| CO₂ = 0 con consumo alto (47) | Error de registro | `co2_t` a nulo y `flag_co2_incoherente = 1` | El valor contradice la relación del resto de filas. El consumo de esas filas es válido y se conserva |
| Nombres con puntos, paréntesis y mayúsculas | Formato | Renombrar a `snake_case` en español | Usarlos sin comillas en SQL |
| Etiquetas como texto libre | Tipos | Convertir a categorías con valores permitidos | Detectar cualquier valor inesperado |
| `NSM` y fecha original | Redundancia | No se incluyen en silver | Su información queda en `ts_fin` y el original se conserva en `data/raw/` |
| Consumos altos y días festivos | Valores poco habituales pero válidos | Se conservan | Reflejan la actividad real de la planta |
| Filas duplicadas | Control sin incidencias | El paso se mantiene como control | Si una versión futura del fichero tuviera duplicados, se eliminarían y quedaría registrado |

No se elimina ningún registro: silver mantiene las 35.040 filas.

## 6. Pipeline de limpieza

El proceso está implementado como un ETL modular en `src/`. Cada módulo corresponde a una fase:

```
src/
├── pipeline.py        # orquesta las fases: python -m src.pipeline
└── etl/
    ├── config.py      # rutas, esquema esperado y reglas de dominio
    ├── extract.py     # descarga y lectura del original; huella SHA-256
    ├── diagnose.py    # controles de calidad, aplicados antes y después
    ├── transform.py   # un paso de limpieza por problema detectado
    ├── validate.py    # reglas que silver debe cumplir antes de guardarse
    └── load.py        # guardado de silver y de los informes
tests/
└── test_transform.py  # pruebas de las correcciones con un ejemplo mínimo
```

Se eligió esta estructura porque el mismo código se reutilizará en las actividades 2 (carga en SQL) y 7 (MLOps). El notebook de EDA importa estas funciones en lugar de repetirlas, de modo que el proceso no está duplicado.

**Ejecución**, desde la raíz del repositorio:

```bash
python -m venv .venv
source .venv/bin/activate          # en Windows: .venv\Scripts\activate
pip install -r requirements.txt

python -m src.pipeline             # original -> silver e informes
python -m pytest                   # pruebas de las transformaciones
```

El pipeline imprime cada fase y se detiene sin guardar la salida si alguna validación falla. Todas las rutas son relativas a la raíz del repositorio.

## 7. Validación de silver

| Regla | Resultado | Cumple |
|---|---|---|
| Filas conservadas = filas originales sin duplicados | 35.040 | Sí |
| `ts_inicio` es de tipo fecha y no tiene duplicados | 0 duplicados | Sí |
| Orden cronológico y sin intervalos faltantes | 0 huecos | Sí |
| Cada intervalo dura 15 minutos | Todos | Sí |
| `dia_semana` y `tipo_dia` coinciden con `ts_inicio` | 0 discrepancias | Sí |
| Categorías sin valores fuera de catálogo | 0 | Sí |
| Medidas numéricas y dentro de rangos físicos | 0 fuera de rango | Sí |
| Nulos de energía solo en lecturas nulas marcadas | 1 | Sí |
| Nulos de CO₂ solo en filas marcadas | 48 | Sí |

Resultado completo en [`reports/01_validacion_silver.csv`](https://github.com/lesliemosquera96-netizen/TFM_Evolve/blob/main/Actividad_1/reports/01_validacion_silver.csv).

## 8. Comparación antes y después

| Indicador | Original | Silver |
|---|---|---|
| Filas | 35.040 | 35.040 |
| Columnas | 11 | 13 |
| Valores nulos | 0 | 53 (introducidos y marcados) |
| Filas duplicadas | 0 | 0 |
| Marcas temporales duplicadas | 0 | 0 |
| Registros fuera de orden | 365 | 0 |
| Intervalos faltantes | 0 | 0 |
| Valores fuera de rango | 0 | 0 |
| Intervalos con todas las medidas a 0 | 1 | 0 |
| CO₂ = 0 con consumo alto | 47 | 0 |

Los 53 nulos de silver son intencionados: 6 corresponden a la lectura nula y 47 al CO₂ incoherente, y todos están identificados con su marca. **No queda ningún problema pendiente** que impida usar silver. La salida está en [`data/silver/consumo_planta_15min.csv`](https://github.com/lesliemosquera96-netizen/TFM_Evolve/tree/main/Actividad_1/data/silver).

## 9. Resultados y conclusiones

**¿Sirven los datos para la idea elegida?** Sí, para el MVP acotado. La serie es completa, tiene una resolución de 15 minutos y muestra patrones claros por hora, día de la semana y festivo. Esto permite plantear una previsión del consumo y compararla con el mismo periodo del día o de la semana anterior. Además, la energía reactiva y el factor de potencia permiten señalar consumos anómalos en reposo como algo a revisar.

**Qué hemos aprendido que afecta al producto:**

- **Horizonte de previsión.** Proponemos prever el consumo del día siguiente por intervalos de 15 minutos, emitiendo la previsión al final de cada día. Lo confirmaremos en la actividad 2.
- **Variables disponibles.** El CO₂, la energía reactiva y el factor de potencia se calculan con el mismo intervalo que el consumo. Solo se podrán usar con retraso.
- **Calendario.** El tipo de carga y los festivos tienen un efecto muy fuerte. Si se confirma que `tipo_carga` es un calendario conocido de antemano, será una de las variables más útiles.

**Limitaciones y posibles sesgos:**

- **Una planta, un año y un sector.** Los resultados describen esta planta siderúrgica en 2018 y no se pueden generalizar a otras industrias sin datos adicionales.
- **Consumo agregado.** Sin medidas por máquina, una anomalía indica algo que investigar, no qué equipo la causa. No se puede demostrar mantenimiento predictivo con estos datos.
- **Sin etiquetas de incidencias.** No sabemos qué periodos corresponden a fallos reales.
- **Calendario coreano.** Los festivos son los de Corea del Sur. En otra ubicación habría que sustituir el calendario.
- **Un solo año.** No permite comparar el mismo mes entre años ni medir tendencias a largo plazo.

**Qué falta y qué cambiaríamos.** Para traducir los resultados a costes necesitaríamos el precio de la electricidad por franja, que no forma parte del MVP. Confirmaremos con el criterio del sector dos hipótesis: que `tipo_carga` es un calendario conocido de antemano, y qué factor de potencia o consumo en reposo debería considerarse relevante para el panel. No cambiamos de fuente: la actual es suficiente para la previsión y su licencia permite un proceso totalmente reproducible.

## 10. Evidencias

| Evidencia | Ubicación |
|---|---|
| Código del ETL | [`src/`](https://github.com/lesliemosquera96-netizen/TFM_Evolve/tree/main/Actividad_1/src) |
| Pruebas | [`tests/test_transform.py`](https://github.com/lesliemosquera96-netizen/TFM_Evolve/tree/main/Actividad_1/tests) |
| EDA con gráficos e interpretación | [`notebooks/01_eda.ipynb`](https://github.com/lesliemosquera96-netizen/TFM_Evolve/blob/main/Actividad_1/notebooks/01_eda.ipynb) |
| Original y silver | [`data/raw/`](https://github.com/lesliemosquera96-netizen/TFM_Evolve/tree/main/Actividad_1/data/silver) y [`data/silver/`](https://github.com/lesliemosquera96-netizen/TFM_Evolve/tree/main/Actividad_1/data/silver) |
| Instrucciones y variables | [`data/README.md`](https://github.com/lesliemosquera96-netizen/TFM_Evolve/blob/main/Actividad_1/data/README.md) |
| Comparación antes/después, acciones y validación | [`reports/`](https://github.com/lesliemosquera96-netizen/TFM_Evolve/tree/main/Actividad_1/reports) |
| Dependencias | [`requirements.txt`](https://github.com/lesliemosquera96-netizen/TFM_Evolve/blob/main/Actividad_1/requirements.txt) |
