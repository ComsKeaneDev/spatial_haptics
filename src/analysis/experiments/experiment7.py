"""
Spectral fidelity (ratio of the dominate frequency)
"""
import re
import argparse
from src.analysis.wav_io import read_wav
from src.analysis.fft import FFT, extract_time_window
from src.analysis.features import find_candidate_peaks, merge_peaks
from src.analysis.plotting import  fit_peak_frequency
import numpy as np

def extract_frequency_from_foldername(folder_name):
    match = re.search(r"(\d+(?:\.\d+)?)", folder_name)
    if match:
        return float(match.group(1))
    return None

def extract_amplitude_from_foldername(folder_name):
    match = re.search(r"amp(\d+(?:\.\d+)?)", folder_name)
    if match:
        return float(match.group(1)) / 10.0
    return None



if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--folder", required=True)
    parser.add_argument("--actual_frequency", type= float, required=True)
    parser.add_argument("--tstart", type=float, default=2.0)
    parser.add_argument("--tend", type=float, default=10.0)
    args = parser.parse_args()

    data, meta = read_wav(args.folder)
    fs = meta["sample_rate"]
    segment = extract_time_window(data, fs, args.tstart, args.tend)

    xf, yf = FFT(segment, meta["sample_rate"])
    peaks_freq, peaks_mag = find_candidate_peaks(segment, meta["sample_rate"])
    merged_peaks = merge_peaks(peaks_freq)

    # f1, err1, A1 = fit_peak_frequency(xf, yf, merged_peaks[0])
    # print(f"Fundamental : {f1:.3f} ± {err1:.3f} Hz")
    # print(f"Amplitude   : {A1:.8f}")
    ## don't touch this is useful for setting a fixed harmonic
    # sum_sq = A1**2
    # for harmonic in range(2, 7):
    #     expected = harmonic * f1
    #     if expected > xf[-1]:
    #         break
    #     f_h, err_h, A_h = fit_peak_frequency(xf, yf, peak_freq=expected, window=5)
    #     sum_sq += A_h**2
    # spectral_fidelity = A1 ** 2 / sum_sq
    # print(f"Spectral fidelity: {spectral_fidelity:.4f}")
    #


    ##
    # cutoff = 300.0  # Hz
    # sum_sq = A1 ** 2
    # harmonic = 2
    # while harmonic * f1 <= cutoff:
    #     expected = harmonic * f1
    #     _, _, A_h = fit_peak_frequency(xf, yf, peak_freq=expected, window=5)
    #     print(f"{harmonic}th harmonic ({expected:.1f} Hz): A/A1 = {A_h / A1:.3f}")
    #     sum_sq += A_h ** 2
    #     harmonic += 1
    # spectral_fidelity = A1 ** 2 / sum_sq
    # print(f"\nSpectral fidelity (≤ {cutoff:.0f} Hz): {spectral_fidelity:.4f}")
    #

    f1, err1, A1 = fit_peak_frequency(xf, yf, merged_peaks[0])
    print(f"Fundamental : {f1:.3f} ± {err1:.3f} Hz")
    print(f"Amplitude   : {A1:.8f}")
    total_power = A1 ** 2
    for harmonic in range(2, 7):
        expected = harmonic * f1
        if expected > xf[-1]:
            break
        _, _, A_h = fit_peak_frequency(xf, yf, peak_freq=expected, window=5)
        total_power += A_h ** 2
    harmonic_power = total_power - A1 ** 2
    hpr = harmonic_power / total_power
    print(f"THD = {100 * hpr:.2f}%")


