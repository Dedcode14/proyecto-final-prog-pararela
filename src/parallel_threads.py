from queue import Queue
from threading import Lock, Thread

from src.config import CHUNK_SIZE
from src.processing import process_signal


def run_threads(signals, fs, workers):
    # Procesa las señales con varios hilos que sacan bloques de una cola de tareas.
    n = len(signals)
    if n == 0:
        return []
    if workers < 1:
        raise ValueError("workers debe ser al menos 1")

    task_queue = Queue()  # bloques pendientes por procesar
    result_queue = Queue()  # resultados que van terminando los hilos
    # Se parte el trabajo en bloques de CHUNK_SIZE señales inicio, fin
    chunks = [(start, min(start + CHUNK_SIZE, n)) for start in range(0, n, CHUNK_SIZE)]
    progress = 0  # contador de señales ya procesadas
    progress_lock = Lock()  # candado, solo un hilo a la vez puede cambiar el contador

    def worker():
        nonlocal progress
        while True:
            task = task_queue.get()  # toma el siguiente bloque
            if task is None:  # la señal de fin, ya no hay más trabajo
                return

            start, end = task
            try:
                results = [process_signal(signals[i], fs) for i in range(start, end)]
            except Exception as error:
                result_queue.put((start, None, error))  # avisa que el bloque falló
            else:
                result_queue.put((start, results, None))
                with progress_lock:
                    progress += end - start

    # Se llena la cola con los bloques y con una señal de fin por cada hilo
    for chunk in chunks:
        task_queue.put(chunk)
    for _ in range(workers):
        task_queue.put(None)

    threads = [Thread(target=worker) for _ in range(workers)]
    for thread in threads:
        thread.start()

    # Se recoge un resultado por bloque y luego se espera a que terminen los hilos
    collected = [result_queue.get() for _ in chunks]
    for thread in threads:
        thread.join()

    for _, _, error in collected:
        if error is not None:
            raise RuntimeError("Error al procesar un bloque de señales") from error

    # Comprobación, no debe faltar ninguna señal
    if progress != n:
        raise RuntimeError(f"Se procesaron {progress} de {n} señales")

    # Los hilos terminan en desorden, se ordenan los bloques por su posición inicial
    collected.sort(key=lambda item: item[0])
    return [result for _, results, _ in collected for result in results]
