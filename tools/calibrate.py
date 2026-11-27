import time

import numpy as np

from src import processing
from src.config import FS, N_SAMPLES, N_SIGNALS

TARGET_SECONDS = 15
SAMPLE = 10


def per_signal(signals, factor):
    processing.WORK_FACTOR = factor
    start = time.perf_counter()
    for s in signals:
        processing.process_signal(s, FS)
    return (time.perf_counter() - start) / len(signals)


def main():
    rng = np.random.default_rng(0)
    signals = rng.normal(size=(SAMPLE, N_SAMPLES))
    per_signal(signals, 1)
    t1 = per_signal(signals, 1)
    t5 = per_signal(signals, 5)
    per_pass = (t5 - t1) / 4
    base = t1 - per_pass
    factor = max(1, round((TARGET_SECONDS / N_SIGNALS - base) / per_pass))
    print(f"time per signal with factor 1: {t1:.4f} s")
    print(f"time per signal with factor 5: {t5:.4f} s")
    print(f"suggested WORK_FACTOR for ~{TARGET_SECONDS} s sequential: {factor}")


if __name__ == "__main__":
    main()
