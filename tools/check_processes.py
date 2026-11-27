import numpy as np

from src.config import FS
from src.parallel_processes import run_processes
from src.processing import process_signal


def main():
    rng = np.random.default_rng(0)
    signals = rng.normal(size=(23, 4096))
    expected = [process_signal(s, FS) for s in signals]
    for workers in (1, 2, 4, 8):
        assert run_processes(signals, FS, workers) == expected, workers
        print(f"OK with {workers} workers")
    assert run_processes(signals[:0], FS, 4) == []
    print("OK with 0 signals")


if __name__ == "__main__":
    main()
