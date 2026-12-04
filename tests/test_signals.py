import numpy as np
import pytest

from src.config import FAULT_RATIO
from src.signals import generate_signals


def test_same_seed_gives_same_signals():
    # Con la misma semilla se generan exactamente los mismos datos
    signals_a, labels_a = generate_signals(10, 1024, 10_000.0, seed=42)
    signals_b, labels_b = generate_signals(10, 1024, 10_000.0, seed=42)

    assert np.array_equal(signals_a, signals_b)
    assert np.array_equal(labels_a, labels_b)


def test_different_seed_gives_different_signals():
    # Con otra semilla los datos deben ser distintos
    signals_a, _ = generate_signals(10, 1024, 10_000.0, seed=1)
    signals_b, _ = generate_signals(10, 1024, 10_000.0, seed=2)

    assert not np.array_equal(signals_a, signals_b)


def test_shape_and_types():
    # Las señales son una tabla de 12 filas por 2048 columnas con decimales
    signals, labels = generate_signals(12, 2048, 10_000.0, seed=42)

    assert signals.shape == (12, 2048)
    assert signals.dtype == np.float64
    assert labels.shape == (12,)
    assert labels.dtype == bool


def test_number_of_faulty_signals():
    # El 30 % de las señales debe llevar falla
    _, labels = generate_signals(40, 512, 10_000.0, seed=42)

    assert labels.sum() == int(40 * FAULT_RATIO)


def test_zero_signals_and_invalid_arguments():
    # Cero señales da una tabla vacía y valores inválidos deben dar error
    signals, labels = generate_signals(0, 1024, 10_000.0, seed=42)
    assert signals.shape == (0, 1024)
    assert labels.shape == (0,)

    with pytest.raises(ValueError):
        generate_signals(-1, 1024, 10_000.0, seed=42)
    with pytest.raises(ValueError):
        generate_signals(5, -1, 10_000.0, seed=42)
    with pytest.raises(ValueError):
        generate_signals(5, 1024, 0, seed=42)