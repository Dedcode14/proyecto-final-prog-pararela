import multiprocessing as mp
from multiprocessing import shared_memory

import numpy as np

from src.config import CHUNK_SIZE
from src.processing import process_signal


def _worker(shm_name, shape, dtype, fs, task_queue, result_queue, counter):
    # Código de cada proceso, abre la memoria compartida y procesa bloques hasta recibir la señal de fin.
    shm = shared_memory.SharedMemory(name=shm_name)  # se conecta a las señales compartidas
    signals = None
    try:
        signals = np.ndarray(shape, dtype=dtype, buffer=shm.buf)
        while True:
            task = task_queue.get()  # toma el siguiente bloque
            if task is None:  # señal de fin: ya no hay más trabajo
                break
            start, end = task
            results = [process_signal(signals[i], fs) for i in range(start, end)]
            result_queue.put((start, results))
            # Candadom solo un proceso a la vez actualiza el contador
            with counter.get_lock():
                counter.value += end - start
    finally:
        # Siempre se cierra la conexión a la memoria compartida
        del signals
        shm.close()


def run_processes(signals, fs, workers):
    # Procesa las señales con varios procesos. Las señales se guardan una sola vez
    # en memoria compartida para no copiarlas a cada proceso.
    n = len(signals)
    if n == 0:
        return []
    signals = np.ascontiguousarray(signals)
    # Se parte el trabajo en bloques inicio, fin
    chunks = [(s, min(s + CHUNK_SIZE, n)) for s in range(0, n, CHUNK_SIZE)]
    ctx = mp.get_context("spawn")  # forma de crear procesos que usa Windows
    shm = shared_memory.SharedMemory(create=True, size=signals.nbytes)
    shared = None
    try:
        # Se copian las señales a la memoria compartida una sola vez
        shared = np.ndarray(signals.shape, dtype=signals.dtype, buffer=shm.buf)
        shared[:] = signals
        task_queue = ctx.Queue()  # bloques pendientes
        result_queue = ctx.Queue()  # resultados terminados
        counter = ctx.Value("i", 0)  # contador de señales procesadas, compartido
        for chunk in chunks:
            task_queue.put(chunk)
        for _ in range(workers):
            task_queue.put(None)  # una señal de fin por proceso
        processes = [
            ctx.Process(
                target=_worker,
                args=(shm.name, signals.shape, signals.dtype, fs, task_queue, result_queue, counter),
            )
            for _ in range(workers)
        ]
        for p in processes:
            p.start()
        # Primero se leen todos los resultados y después se espera a los procesos;
        # al revés, el programa podría quedarse trabado.
        collected = [result_queue.get() for _ in chunks]
        for p in processes:
            p.join()
        assert counter.value == n  # comprobación, no debe faltar ninguna señal
        # Los procesos terminan en desorden, se ordenan por posición inicial
        collected.sort(key=lambda item: item[0])
        return [result for _, results in collected for result in results]
    finally:
        # Siempre se libera la memoria compartida, aunque haya un error
        del shared
        shm.close()
        shm.unlink()
