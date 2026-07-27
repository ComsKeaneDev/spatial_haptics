import numpy as np 
from scipy.signal import find_peaks
from .fft import FFT
from src.analysis.plotting import  fit_peak_frequency

def RMS_energy(data):
    return np.sqrt(np.mean(np.abs(data) ** 2))

def find_candidate_peaks(data, fs):
    xf, yf = FFT(data, fs)
    peaks, _ = find_peaks(yf, prominence=np.max(yf) * 0.3)
    return xf[peaks], yf[peaks]


def merge_peaks(peaks, tolerance=5.0):
    if len(peaks) == 0:
        return np.array([])
    # no need to sort the array
    merged = []
    current = [peaks[0]]
    for peak in peaks[1:]:
        if peak - current[-1] <= tolerance:
            current.append(peak)
        else:
            merged.append(np.mean(current))
            current = [peak]
    merged.append(np.mean(current))
    return np.array(merged)

def calculate_thd(data, fs, max_harmonic=5):
    xf, yf = FFT(data, fs)
    peaks_freq, _ = find_candidate_peaks(data, fs)
    merged_peaks = merge_peaks(peaks_freq)
    f1, _, A1 = fit_peak_frequency(xf, yf, merged_peaks[0])
    # print(f"A1 = {A1:.6e}")
    total_power = A1**2
    for harmonic in range(2, max_harmonic+1):
        expected = harmonic * f1
        if expected > xf[-1]:
            break
        _, _, A_h = fit_peak_frequency(xf, yf, peak_freq=expected, window=5)
        # print(f"H{harmonic}: {A_h:.6e} ({A_h / A1:.3f})")
        total_power += A_h ** 2
    harmonic_power = total_power - A1**2
    hpr = harmonic_power / total_power
    return hpr