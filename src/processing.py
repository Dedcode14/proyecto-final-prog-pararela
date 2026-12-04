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
    # Revisa uns señal y dice si tiene falla. Es el trabajo que se reparte entre hilos y procesos.
    n = len(signal)
    freqs = np.fft.rfftfreq(n, 1 / fs)  # a qué frecuencia corresponde cada valor
    keep = (freqs >= FILTER_LOW) & (freqs <= FILTER_HIGH)  # frecuencias que se conservan
    x = signal - signal.mean()  # se quita el nivel promedio de la señal

    # Filtro, se pasa a frecuencias, se borra lo que sobra y se regresa al tiempo.
    # Se repite WORK_FACTOR veces para que la tarea tarde lo suficiente.
    for _ in range(WORK_FACTOR):
        spectrum = np.fft.rfft(x)
        spectrum[~keep] = 0
        x = np.fft.irfft(spectrum, n=n)

    # Se mide qué tanta fuerza tiene cada frecuencia 
    magnitude = np.abs(np.fft.rfft(x * np.hanning(n)))
    band = (freqs >= FAULT_FREQ - FAULT_BAND) & (freqs <= FAULT_FREQ + FAULT_BAND)
    noise = float(np.median(magnitude[keep]))  # nivel típico de ruido
    band_peak = float(magnitude[band].max())  # el pico más alto cerca de 800 Hz

    # Hay falla si ese pico sobresale mucho por encima del ruido
    return {
        "dominant_freq": float(freqs[np.argmax(magnitude)]),
        "band_peak": band_peak,
        "fault_detected": bool(band_peak > DETECTION_RATIO * noise),
    }
