# Parámetros del experimento, todos los archivos leen sus valores desde aquí.

FS = 10_000  # frecuencia de muestreo, lecturas por segundo del sensor
N_SAMPLES = 65_536  # lecturas (muestras) que tiene cada señal
N_SIGNALS = 400  # cantidad de señales a procesar
SEED = 42  # semilla fija para que los datos sean siempre los mismos
FAULT_FREQ = 800  # frecuencia (Hz) que aparece cuando hay una falla
FAULT_BAND = 10  # margen alrededor de la frecuencia de falla (800 ± 10 Hz)
FAULT_AMPLITUDE = 0.3  # fuerza de la falla que se agrega a las señales
FAULT_RATIO = 0.3  # proporción de señales que llevan falla (30 %)
FILTER_LOW = 20  # el filtro deja pasar desde 20 Hz
FILTER_HIGH = 2000  # hasta 2000 Hz, lo demás se considera ruido
DETECTION_RATIO = 8  # el pico debe ser 8 veces mayor al ruido para marcar falla
CHUNK_SIZE = 10  # señales por bloque de trabajo
WORK_FACTOR = 22  # veces que se repite el filtro, para que cada tarea pese lo suficiente