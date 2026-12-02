from queue import Queue
from threading import Lock, Thread

from src.config import CHUNK_SIZE
from src.processing import process_signal


def run_threads(signals, fs, workers):
    n = len(signals)
    if n == 0:
        return []
    if workers < 1:
        raise ValueError("workers debe ser al menos 1")

    task_queue = Queue()
    result_queue = Queue()
    chunks = [(start, min(start + CHUNK_SIZE, n)) for start in range(0, n, CHUNK_SIZE)]
    progress = 0
    progress_lock = Lock()

    def worker():
        nonlocal progress
        while True:
            task = task_queue.get()
            if task is None:
                return

            start, end = task
            try:
                results = [process_signal(signals[i], fs) for i in range(start, end)]
            except Exception as error:
                result_queue.put((start, None, error))
            else:
                result_queue.put((start, results, None))
                with progress_lock:
                    progress += end - start

    for chunk in chunks:
        task_queue.put(chunk)
    for _ in range(workers):
        task_queue.put(None)

    threads = [Thread(target=worker) for _ in range(workers)]
    for thread in threads:
        thread.start()

    collected = [result_queue.get() for _ in chunks]
    for thread in threads:
        thread.join()

    for _, _, error in collected:
        if error is not None:
            raise RuntimeError("Error al procesar un bloque de señales") from error

    if progress != n:
        raise RuntimeError(f"Se procesaron {progress} de {n} señales")

    collected.sort(key=lambda item: item[0])
    return [result for _, results, _ in collected for result in results]
