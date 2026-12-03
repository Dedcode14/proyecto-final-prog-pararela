# Procesamiento Paralelo de Señales Sintéticas

## Qué hace el proyecto
Este proyecto genera señales sintéticas de vibración, aplica filtrado en frecuencia y análisis espectral (FFT) con NumPy para detectar una frecuencia de falla de 800 Hz.
Implementa tres versiones equivalentes del procesamiento: secuencial, concurrente con hilos (`threading`) y paralela con procesos (`multiprocessing` y memoria compartida).
Finalmente, evalúa su desempeño mediante tiempos de ejecución, speedup y eficiencia con 1, 2, 4 y 8 trabajadores.

## Requisitos y versión de Python
- Python 3.10 o superior
- Librerías listadas en `requirements.txt` (`numpy`, `matplotlib`, `pytest`)

## Instalación
En Linux / WSL2:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

En Windows (PowerShell):
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Cómo correr las pruebas
```bash
pytest
```

## Cómo correr el benchmark
Modo completo (usa `N_SIGNALS` de `src/config.py`):
```bash
python -m src.benchmark
```

Modo rápido (usa 40 señales para pruebas):
```bash
python -m src.benchmark --rapido
```

## Cómo generar las gráficas
Después de ejecutar el benchmark (que genera `results/summary.csv`):
```bash
python -m src.plot_results
```

## Estructura de carpetas
- `.gitignore`: archivos y carpetas excluidos de Git.
- `README.md`: documentación principal e instrucciones de uso.
- `requirements.txt`: dependencias del proyecto.
- `docs/architecture.md`: diagrama de arquitectura del sistema concurrente.
- `docs/diseno_del_sistema.md`: diseño técnico, componentes, flujos y mitigación de problemas.
- `src/__init__.py`: marcador de paquete Python.
- `src/config.py`: constantes y parámetros globales del experimento.
- `src/signals.py`: generación reproducible de señales sintéticas y etiquetas de falla.
- `src/processing.py`: filtrado espectral y detección de falla para una señal individual.
- `src/sequential.py`: ejecución secuencial de referencia.
- `src/parallel_threads.py`: ejecución concurrente basada en hilos, colas y lock.
- `src/parallel_processes.py`: ejecución paralela basada en procesos, colas y memoria compartida.
- `src/benchmark.py`: medición de tiempos, validación de correctitud y exportación de CSV/hardware.
- `src/plot_results.py`: generación de gráficas de speedup y eficiencia en PNG (150 dpi).
- `tests/test_signals.py`: pruebas unitarias de generación de señales y reproducibilidad.
- `tests/test_correctness.py`: pruebas de exactitud y equivalencia entre versiones.
- `tools/calibrate.py`: utilidad para calibrar el factor de carga (`WORK_FACTOR`).
- `tools/check_processes.py`: script de verificación rápida para la versión con procesos.
- `results/raw_times.csv`: tiempos individuales de todas las repeticiones del benchmark.
- `results/summary.csv`: tabla resumen con medianas, speedup y eficiencia.
- `results/machine.txt`: especificaciones de hardware y entorno donde se realizó la medición oficial.
- `results/speedup.png`: gráfica comparativa de speedup frente al número de trabajadores.
- `results/efficiency.png`: gráfica comparativa de eficiencia frente al número de trabajadores.

## Tabla final de resultados
Mediana de 5 repeticiones por configuración sobre 400 señales de 65,536 muestras (`WORK_FACTOR = 22`), medida en un equipo con Intel Core i5-11400H (6 núcleos físicos, 12 lógicos), Windows y Python 3.13.

| Modo | Trabajadores | Mediana (s) | Speedup | Eficiencia |
| :--- | :---: | :---: | :---: | :---: |
| Secuencial | 1 | 12.33 | 1.00 | 1.00 |
| Hilos | 1 | 12.31 | 1.00 | 1.00 |
| Hilos | 2 | 4.75 | 2.59 | 1.30 |
| Hilos | 4 | 2.57 | 4.79 | 1.20 |
| Hilos | 8 | 2.44 | 5.06 | 0.63 |
| Procesos | 1 | 13.17 | 0.94 | 0.94 |
| Procesos | 2 | 7.11 | 1.73 | 0.87 |
| Procesos | 4 | 4.54 | 2.72 | 0.68 |
| Procesos | 8 | 5.35 | 2.31 | 0.29 |

## Integrantes
- Alan Ricardo Alvarado Ahedo
- Bryan Aarón Avila Arellano
- Diego Alejandro Orozco Sánchez
- Francisco Julián Barajas Ramirez