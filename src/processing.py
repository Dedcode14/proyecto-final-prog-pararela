import numpy as np

from src.config import (
    DETECTION_RATIO,
    FAULT_BAND,
    FAULT_FREQ,
    FILTER_HIGH,
    FILTER_LOW,
    WORK_FACTOR,
)


def process_signal(signal, fs):
    n = len(signal)
    freqs = np.fft.rfftfreq(n, 1 / fs)
    keep = (freqs >= FILTER_LOW) & (freqs <= FILTER_HIGH)
    x = signal - signal.mean()
    for _ in range(WORK_FACTOR):
        spectrum = np.fft.rfft(x)
        spectrum[~keep] = 0
        x = np.fft.irfft(spectrum, n=n)
    magnitude = np.abs(np.fft.rfft(x * np.hanning(n)))
    band = (freqs >= FAULT_FREQ - FAULT_BAND) & (freqs <= FAULT_FREQ + FAULT_BAND)
    noise = float(np.median(magnitude[keep]))
    band_peak = float(magnitude[band].max())
    return {
        "dominant_freq": float(freqs[np.argmax(magnitude)]),
        "band_peak": band_peak,
        "fault_detected": bool(band_peak > DETECTION_RATIO * noise),
    }
