from src.processing import process_signal


def run_sequential(signals, fs):
    return [process_signal(signal, fs) for signal in signals]
