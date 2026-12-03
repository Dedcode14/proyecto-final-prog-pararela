import numpy as np
import pytest

from src.parallel_threads import run_threads
from src.sequential import run_sequential


@pytest.mark.parametrize("workers", [1, 2, 4, 8])
def test_threads_match_sequential_and_preserve_order(workers):
    signals = np.random.default_rng(42).normal(size=(23, 1024))

    assert run_threads(signals, 10_000, workers) == run_sequential(signals, 10_000)


def test_threads_return_empty_list_for_no_signals():
    assert run_threads([], 10_000, 4) == []


def test_threads_reject_zero_workers_for_nonempty_input():
    signals = np.ones((1, 1024))

    with pytest.raises(ValueError, match="workers"):
        run_threads(signals, 10_000, 0)
