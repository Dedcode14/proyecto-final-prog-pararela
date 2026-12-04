import numpy as np

from src.config import FAULT_AMPLITUDE, FAULT_FREQ, FAULT_RATIO


def generate_signals(
    n_signals: int, n_samples: int, fs: float, seed: int
) -> tuple[np.ndarray, np.ndarray]:
    # Crea las señales de prueba y devuelve también cuáles llevan falla.
    # Con la misma semilla siempre salen exactamente los mismos datos.
    if n_signals < 0:
        raise ValueError("n_signals must be non-negative")
    if n_samples < 0:
        raise ValueError("n_samples must be non-negative")
    if fs <= 0:
        raise ValueError("fs must be positive")

    rng = np.random.default_rng(seed)
    t = np.arange(n_samples, dtype=np.float64) / fs  # el tiempo de cada muestra

    if n_signals == 0:
        return (
            np.empty((0, n_samples), dtype=np.float64),
            np.empty((0,), dtype=bool),
        )

    # Se elige al azar qué señales tendrán falla 
    n_faults = int(n_signals * FAULT_RATIO)
    labels = np.zeros(n_signals, dtype=bool)
    if n_faults > 0:
        fault_indices = rng.choice(n_signals, size=n_faults, replace=False)
        labels[fault_indices] = True

    # Vibración normal de la máquina, dos frecuencias, 50 Hz y 150 Hz
    base_signal = np.sin(2.0 * np.pi * 50.0 * t) + 0.5 * np.sin(2.0 * np.pi * 150.0 * t)
    signals = np.empty((n_signals, n_samples), dtype=np.float64)

    for i in range(n_signals):
        # Cada señal es la vibración normal con distinta fuerza, más ruido
        amp_factor = rng.uniform(0.8, 1.2)
        noise = rng.normal(loc=0.0, scale=1.0, size=n_samples)
        signal = base_signal * amp_factor + noise

        # A las señales con falla se les suma la vibración de 800 Hz
        if labels[i]:
            phase = rng.uniform(0.0, 2.0 * np.pi)
            fault_component = FAULT_AMPLITUDE * np.sin(
                2.0 * np.pi * FAULT_FREQ * t + phase
            )
            signal = signal + fault_component

        signals[i] = signal

    return signals, labels
