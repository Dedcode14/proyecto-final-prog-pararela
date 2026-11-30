import argparse
import csv
import os
import platform
import statistics
import time
from pathlib import Path

from src.config import FS, N_SAMPLES, N_SIGNALS, SEED
from src.parallel_processes import run_processes
from src.parallel_threads import run_threads
from src.sequential import run_sequential
from src.signals import generate_signals

REPETICIONES = 5
TRABAJADORES = [1, 2, 4, 8]
SENALES_MODO_RAPIDO = 40
RESULTS_DIR = Path("results")


def medir_ejecucion(func, *args):
    """Medir una ejecución con reloj de alta resolución y devuelve (resultado, segundos)"""
    inicio = time.perf_counter()
    resultado = func(*args)
    segundos = time.perf_counter() - inicio
    return resultado, segundos


def obtener_procesador():
    """Para obtener el nombre del procesador en Windows o Linux / WSL2."""
    proc = platform.processor()
    if proc and proc.lower() not in ("unknown", platform.machine().lower()):
        return proc
    cpuinfo = Path("/proc/cpuinfo")
    if cpuinfo.exists():
        for linea in cpuinfo.read_text(encoding="utf-8", errors="ignore").splitlines():
            if linea.lower().startswith("model name"):
                return linea.split(":", 1)[1].strip()
    return proc or platform.machine() or "Desconocido"


def guardar_csv(ruta, encabezados, filas):
    with ruta.open("w", newline="", encoding="utf-8") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(encabezados)
        escritor.writerows(filas)


def guardar_info_maquina(ruta):
    info = [
        f"Núcleos lógicos: {os.cpu_count()}",
        f"Procesador: {obtener_procesador()}",
        f"Sistema operativo: {platform.system()} {platform.release()} ({platform.platform()})",
        f"Versión de Python: {platform.python_version()}",
    ]
    ruta.write_text("\n".join(info) + "\n", encoding="utf-8")


def imprimir_resumen(resumen):
    print(f"{'Modo':<14} {'Trabajadores':>12} {'Mediana (s)':>14} {'Speedup':>10} {'Eficiencia':>12}")
    print("-" * 66)
    for modo, workers, mediana, speedup, eficiencia in resumen:
        print(f"{modo:<14} {workers:>12d} {mediana:>14.4f} {speedup:>10.2f} {eficiencia:>12.2f}")


def main():
    # Argumento opcional para pruebas rápidas (40 señales)
    parser = argparse.ArgumentParser(
        description="Benchmark de procesamiento de señales: secuencial vs hilos vs procesos."
    )
    parser.add_argument(
        "--rapido",
        "--fast",
        action="store_true",
        help=f"Usa {SENALES_MODO_RAPIDO} señales en lugar de {N_SIGNALS} para pruebas rápidas.",
    )
    args = parser.parse_args()

    n_signals = SENALES_MODO_RAPIDO if args.rapido else N_SIGNALS

    # Generación de datos una sola vez, fuera de la medición
    signals, _ = generate_signals(n_signals, N_SAMPLES, FS, SEED)

    # Ejecución secuencial de referencia para comprobar correctitud
    referencia = run_sequential(signals, FS)

    tiempos_crudos = []
    resumen = []

    # Medición secuencial (5 repeticiones)
    tiempos_seq = []
    for rep in range(1, REPETICIONES + 1):
        resultado, segundos = medir_ejecucion(run_sequential, signals, FS)
        if resultado != referencia:
            raise RuntimeError(
                f"Error de correctitud en modo 'secuencial' (repetición {rep}): "
                "el resultado difiere de la referencia."
            )
        tiempos_seq.append(segundos)
        tiempos_crudos.append(["secuencial", 1, rep, f"{segundos:.6f}"])

    mediana_seq = statistics.median(tiempos_seq)
    resumen.append(("secuencial", 1, mediana_seq, 1.0, 1.0))

    # Medición de hilos y procesos con 1, 2, 4 y 8 trabajadores (5 repeticiones cada uno)
    modos_paralelos = [
        ("hilos", run_threads),
        ("procesos", run_processes),
    ]

    for nombre_modo, funcion in modos_paralelos:
        for workers in TRABAJADORES:
            tiempos_modo = []
            for rep in range(1, REPETICIONES + 1):
                resultado, segundos = medir_ejecucion(funcion, signals, FS, workers)
                if resultado != referencia:
                    raise RuntimeError(
                        f"Error de correctitud en modo '{nombre_modo}' con {workers} "
                        f"trabajadores (repetición {rep}): el resultado difiere de la referencia."
                    )
                tiempos_modo.append(segundos)
                tiempos_crudos.append([nombre_modo, workers, rep, f"{segundos:.6f}"])

            mediana = statistics.median(tiempos_modo)
            speedup = mediana_seq / mediana
            eficiencia = speedup / workers
            resumen.append((nombre_modo, workers, mediana, speedup, eficiencia))

    # Escritura de archivos en results/
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    guardar_csv(
        RESULTS_DIR / "raw_times.csv",
        ["modo", "trabajadores", "repetición", "segundos"],
        tiempos_crudos,
    )

    filas_resumen = [
        [modo, workers, f"{mediana:.6f}", f"{speedup:.4f}", f"{eficiencia:.4f}"]
        for modo, workers, mediana, speedup, eficiencia in resumen
    ]
    guardar_csv(
        RESULTS_DIR / "summary.csv",
        ["modo", "trabajadores", "mediana", "speedup", "eficiencia"],
        filas_resumen,
    )

    guardar_info_maquina(RESULTS_DIR / "machine.txt")
    imprimir_resumen(resumen)


if __name__ == "__main__":
    main()