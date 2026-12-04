import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

RESULTS_DIR = Path("results")
SUMMARY_PATH = RESULTS_DIR / "summary.csv"
DPI = 150


def cargar_resumen(ruta):
    # Lee summary.csv y agrupa los datos por modo hilos o procesos
    datos = {"hilos": [], "procesos": []}
    with ruta.open("r", newline="", encoding="utf-8") as archivo:
        lector = csv.DictReader(archivo)
        for fila in lector:
            modo = fila["modo"]
            if modo in datos:
                datos[modo].append(
                    {
                        "trabajadores": int(fila["trabajadores"]),
                        "speedup": float(fila["speedup"]),
                        "eficiencia": float(fila["eficiencia"]),
                    }
                )
    for modo in datos:
        datos[modo].sort(key=lambda item: item["trabajadores"])
    return datos


def graficar_speedup(datos, ruta_salida):
    # Gráfica de aceleración
    x_hilos = [d["trabajadores"] for d in datos["hilos"]]
    y_hilos = [d["speedup"] for d in datos["hilos"]]
    x_procesos = [d["trabajadores"] for d in datos["procesos"]]
    y_procesos = [d["speedup"] for d in datos["procesos"]]
    x_ideal = sorted(set(x_hilos + x_procesos))

    plt.figure(figsize=(8, 5))
    plt.plot(x_hilos, y_hilos, marker="o", linewidth=2, label="Hilos")
    plt.plot(x_procesos, y_procesos, marker="s", linewidth=2, label="Procesos")
    plt.plot(
        x_ideal,
        x_ideal,
        linestyle="--",
        color="gray",
        linewidth=1.5,
        label="Speedup ideal",
    )

    plt.title("Speedup vs. Número de Trabajadores")
    plt.xlabel("Trabajadores")
    plt.ylabel("Speedup")
    plt.xticks(x_ideal)
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.savefig(ruta_salida, dpi=DPI)
    plt.close()


def graficar_eficiencia(datos, ruta_salida):
    # Gráfica de eficiencia 
    x_hilos = [d["trabajadores"] for d in datos["hilos"]]
    y_hilos = [d["eficiencia"] for d in datos["hilos"]]
    x_procesos = [d["trabajadores"] for d in datos["procesos"]]
    y_procesos = [d["eficiencia"] for d in datos["procesos"]]
    x_ideal = sorted(set(x_hilos + x_procesos))
    y_ideal = [1.0 for _ in x_ideal]

    plt.figure(figsize=(8, 5))
    plt.plot(x_hilos, y_hilos, marker="o", linewidth=2, label="Hilos")
    plt.plot(x_procesos, y_procesos, marker="s", linewidth=2, label="Procesos")
    plt.plot(
        x_ideal,
        y_ideal,
        linestyle="--",
        color="gray",
        linewidth=1.5,
        label="Eficiencia ideal",
    )

    plt.title("Eficiencia vs. Número de Trabajadores")
    plt.xlabel("Trabajadores")
    plt.ylabel("Eficiencia")
    plt.xticks(x_ideal)
    plt.ylim(0, max(1.15, max(y_hilos + y_procesos) * 1.1))
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.savefig(ruta_salida, dpi=DPI)
    plt.close()


def main():
    # Genera las dos gráficas a partir de results/summary.csv
    if not SUMMARY_PATH.exists():
        raise FileNotFoundError(
            f"No se encontró {SUMMARY_PATH}. Ejecuta primero 'python -m src.benchmark'."
        )

    datos = cargar_resumen(SUMMARY_PATH)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    graficar_speedup(datos, RESULTS_DIR / "speedup.png")
    graficar_eficiencia(datos, RESULTS_DIR / "efficiency.png")


if __name__ == "__main__":
    main()
