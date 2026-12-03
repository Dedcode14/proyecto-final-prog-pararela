import pytest

from src.parallel_processes import run_processes
from src.parallel_threads import run_threads
from src.sequential import run_sequential
from src.signals import generate_signals


def _extract_predicted_fault(result: dict) -> bool:
    for key in ("fault_detected", "has_fault", "fault", "is_fault", "detected"):
        if key in result:
            return bool(result[key])
    raise KeyError(f"No fault flag key found in result dict: {list(result.keys())}")

def test_sequential_accuracy_at_least_95_percent():
    fs = 8192.0
    signals, labels = generate_signals(23, 4096, fs, seed=42)
    results = run_sequential(signals, fs)

    assert len(results) == len(labels)
    correct = sum(
        1
        for res, expected in zip(results, labels)
        if _extract_predicted_fault(res) == bool(expected)
    )
    accuracy = correct / len(labels)
    assert accuracy >= 0.95


@pytest.mark.parametrize("workers", [1, 2, 4, 8])
def test_threads_matches_sequential_on_23_signals(workers):
    fs = 8192.0
    signals, _ = generate_signals(23, 4096, fs, seed=42)

    expected = run_sequential(signals, fs)
    actual = run_threads(signals, fs, workers)

    assert actual == expected


@pytest.mark.parametrize("workers", [1, 2, 4])
def test_processes_matches_sequential_on_23_signals(workers):
    fs = 8192.0
    signals, _ = generate_signals(23, 4096, fs, seed=42)

    expected = run_sequential(signals, fs)
    actual = run_processes(signals, fs, workers)

    assert actual == expected


def test_zero_signals_across_all_versions():
    fs = 8192.0
    signals, _ = generate_signals(0, 4096, fs, seed=42)

    assert run_sequential(signals, fs) == []
    assert run_threads(signals, fs, 2) == []
    assert run_processes(signals, fs, 2) == []


def test_single_signal_across_all_versions():
    fs = 8192.0
    signals, _ = generate_signals(1, 4096, fs, seed=42)

    seq_res = run_sequential(signals, fs)
    thr_res = run_threads(signals, fs, 2)
    proc_res = run_processes(signals, fs, 2)

    assert len(seq_res) == 1
    assert thr_res == seq_res
    assert proc_res == seq_res