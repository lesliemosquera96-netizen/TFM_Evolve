"""Pipeline de la actividad 1: original -> silver.

Uso, desde la raíz del repositorio:

    python -m src.pipeline              # usa data/raw/Steel_industry_data.csv
    python -m src.pipeline --descargar  # descarga antes el ZIP oficial de UCI

Pasos: extracción -> diagnóstico -> limpieza -> validación -> guardado.
"""

import argparse
import sys

from Actividad_1.src.etl import diagnose, extract, load, transform
from Actividad_1.src.etl import validate
from Actividad_1.src.etl.config import RAW_FILE, REPORTS_DIR, SILVER_FILE


def run(descargar: bool = False) -> int:
    # 1. Extracción
    if descargar:
        extract.download_raw()
    raw = extract.load_raw(RAW_FILE)
    huella = extract.sha256(RAW_FILE)
    print(f"[1/5] Original cargado: {raw.shape[0]} filas x {raw.shape[1]} columnas")
    print(f"      SHA-256: {huella}")

    # 2. Diagnóstico del original
    antes = diagnose.diagnose_raw(raw)
    print(f"[2/5] Diagnóstico del original: {antes}")

    # 3. Limpieza
    silver, acciones = transform.transform(raw)
    print("[3/5] Limpieza aplicada:")
    print(acciones.to_string(index=False))

    # 4. Validación
    filas_esperadas = len(raw) - int(raw.duplicated().sum())
    validacion = validate.validate(silver, filas_esperadas)
    print("[4/5] Validación de silver:")
    print(validacion.to_string(index=False))
    if not validacion["cumple"].all():
        print("ERROR: silver no supera la validación. No se guarda la salida.")
        return 1

    # 5. Guardado
    despues = diagnose.diagnose_silver(silver)
    comparacion = diagnose.comparar(antes, despues)
    load.save_silver(silver, SILVER_FILE)
    load.save_reports(
        {
            "01_calidad_antes_despues": comparacion,
            "01_acciones_limpieza": acciones.set_index("paso"),
            "01_validacion_silver": validacion.set_index("regla"),
        },
        metadatos={
            "fichero_original": str(RAW_FILE.relative_to(RAW_FILE.parents[2])),
            "sha256_original": huella,
            "fichero_silver": str(SILVER_FILE.relative_to(SILVER_FILE.parents[2])),
            "filas_silver": len(silver),
        },
    )
    print("[5/5] Comparación antes/después:")
    print(comparacion.to_string())
    print(f"Silver guardado en {SILVER_FILE}")
    print(f"Informes guardados en {REPORTS_DIR}")
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description="ETL actividad 1: original -> silver")
    parser.add_argument("--descargar", action="store_true",
                        help="descarga el ZIP oficial de UCI si no existe el original")
    args = parser.parse_args()
    sys.exit(run(descargar=args.descargar))


if __name__ == "__main__":
    main()
