from src.processing import process_signal


def run_sequential(signals, fs: float) -> list[dict]:
    # Versión de referencia, procesa las señales una por una sin paralelismo
    # Las otras versiones deben dar exactamente este mismo resultado
    if len(signals) == 0:
        return []

    return [process_signal(signal, fs) for signal in signals]