from src.processing import process_signal


def run_sequential(signals, fs: float) -> list[dict]:
    if len(signals) == 0:
        return []

    return [process_signal(signal, fs) for signal in signals]