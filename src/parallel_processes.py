import multiprocessing as mp
from multiprocessing import shared_memory

import numpy as np

from src.config import CHUNK_SIZE
from src.processing import process_signal


def _worker(shm_name, shape, dtype, fs, task_queue, result_queue, counter):
    shm = shared_memory.SharedMemory(name=shm_name)
    signals = None
    try:
        signals = np.ndarray(shape, dtype=dtype, buffer=shm.buf)
        while True:
            task = task_queue.get()
            if task is None:
                break
            start, end = task
            results = [process_signal(signals[i], fs) for i in range(start, end)]
            result_queue.put((start, results))
            with counter.get_lock():
                counter.value += end - start
    finally:
        del signals
        shm.close()


def run_processes(signals, fs, workers):
    n = len(signals)
    if n == 0:
        return []
    signals = np.ascontiguousarray(signals)
    chunks = [(s, min(s + CHUNK_SIZE, n)) for s in range(0, n, CHUNK_SIZE)]
    ctx = mp.get_context("spawn")
    shm = shared_memory.SharedMemory(create=True, size=signals.nbytes)
    shared = None
    try:
        shared = np.ndarray(signals.shape, dtype=signals.dtype, buffer=shm.buf)
        shared[:] = signals
        task_queue = ctx.Queue()
        result_queue = ctx.Queue()
        counter = ctx.Value("i", 0)
        for chunk in chunks:
            task_queue.put(chunk)
        for _ in range(workers):
            task_queue.put(None)
        processes = [
            ctx.Process(
                target=_worker,
                args=(shm.name, signals.shape, signals.dtype, fs,
                      task_queue, result_queue, counter),
            )
            for _ in range(workers)
        ]
        for p in processes:
            p.start()
        collected = [result_queue.get() for _ in chunks]
        for p in processes:
            p.join()
        assert counter.value == n
        collected.sort(key=lambda item: item[0])
        return [result for _, results in collected for result in results]
    finally:
        del shared
        shm.close()
        shm.unlink()
