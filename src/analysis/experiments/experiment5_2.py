"""
Envelop Analysis (Hilbert Transform) over frequencies (new version)
"""

from src.analysis.analysis import analyse_HT
import matplotlib.pyplot as plt
import argparse
import numpy as np
from scipy.signal import find_peaks
from scipy.optimize import curve_fit
import re
import os

window = 3

def extract_amplitude_from_foldername(folder_name):
    match = re.search(r"amp(\d+)", folder_name)
    if match:
        return float(match.group(1))
    return None

def extract_frequency_from_foldername(folder_name):
    match = re.search(r"(\d+(?:\.\d+)?)Hz", folder_name)
    if match:
        return float(match.group(1))
    return None

def find_peak_envelope(envelope, fs, command_frequency):
    dis = int(fs / command_frequency)
    peaks, _ = find_peaks(envelope, distance=dis)
    return peaks, envelope[peaks]

def compute_moving_mean(envelope_peaks):
    moving_mean = np.convolve(envelope_peaks, np.ones(window) / window, mode="valid")
    delta = np.abs(np.diff(moving_mean))
    return moving_mean, delta

def find_baseline(peaks, delta, fs, start, end):
    time = peaks[window:] / fs
    baseline_idx = np.where((time >= start) & (time <= end))[0]
    baseline = delta[baseline_idx]
    return np.mean(baseline)

def search_peaks(delta):
    peaks, _ = find_peaks(delta, prominence=np.max(delta)*0.2)
    return peaks, delta[peaks]

def find_settle_start(peak_candidate, delta, baseline, consecutive=3):
    peak_idx = peak_candidate[0]
    threshold = max(0.001, 0.05 * np.max(delta))
    for i in range(peak_idx, consecutive - 1, -1):
        if np.all(delta[i-consecutive+1:i+1] < threshold):
            return i
    return 0

def find_settle_end(peak_candidates, delta, baseline, consecutive=3):
    peak_idx = peak_candidates[np.argmax(delta[peak_candidates])]
    threshold = max(0.001, 0.05 * np.max(delta))
    for i in range(peak_idx, len(delta) - consecutive):
        if np.all(delta[i:i+consecutive] < threshold):
            return i
    return len(delta) - 1

def find_settle_duration(peaks, envelope_peaks, fs):
    moving_mean, delta = compute_moving_mean(envelope_peaks)
    baseline1 = find_baseline(peaks, delta, fs, 0.3, 0.8)
    baseline2 = find_baseline(peaks, delta, fs, 3, 8)
    time = peaks[window:] / fs
    peak_candidates, _ = search_peaks(delta)
    point_start = find_settle_start(peak_candidates, delta, baseline1)
    point_end = find_settle_end(peak_candidates, delta, baseline2)
    settle_time = time[point_end]-time[point_start]
    return settle_time


def analyse_settling_time(wav_file, freq, tstart, tend):
    result = analyse_HT(wav_file, tstart, tend)
    envelope = result["envelope"]
    fs = result["fs"]
    peaks, envelope_peaks = find_peak_envelope(envelope, fs, freq)
    return find_settle_duration(peaks, envelope_peaks, fs)


def load_settling_time(parent_folder, tstart, tend, selected_amp=0.01):
    frequencies = []
    settling_mean = []
    settling_std = []
    amplitudes = []
    for freq_folder in sorted(os.listdir(parent_folder)):
        freq = extract_frequency_from_foldername(freq_folder)
        if freq is None:
            continue
        freq_path = os.path.join(parent_folder, freq_folder)
        if not os.path.isdir(freq_path):
            continue
        for amp_folder in sorted(os.listdir(freq_path)):
            amp_path = os.path.join(freq_path, amp_folder)
            if not os.path.isdir(amp_path):
                continue
            try:
                amp = float(amp_folder.split("_")[1])
            except (IndexError, ValueError):
                continue
            if selected_amp is not None and not np.isclose(amp, selected_amp):
                continue
            wav_files = sorted(f for f in os.listdir(amp_path) if f.lower().endswith(".wav"))
            if len(wav_files) == 0:
                continue
            settle_times = []
            for wav in wav_files:
                wav_path = os.path.join(amp_path, wav)
                settle_times.append(analyse_settling_time(wav_path, freq, tstart, tend))
            frequencies.append(freq)
            amplitudes.append(amp)
            settling_mean.append(np.mean(settle_times))
            settling_std.append(np.std(settle_times, ddof=1))
    return (np.array(frequencies), np.array(amplitudes), np.array(settling_mean), np.array(settling_std),)

def power_law(x, r, A):
    return A * x**(-r)

def plot_settling_time(freqs, amps, settle_mean, settle_std):
    plt.figure(figsize=(6,4))
    for amp in np.unique(amps):
        mask = amps == amp
        idx = np.argsort(freqs[mask])
        p0 = [0.7, 1.5]
        f = freqs[mask][idx]
        t = settle_mean[mask][idx]
        err = settle_std[mask][idx]
        fit_mask = (f >= 200) & (f <= 350)
        popt, pcov = curve_fit(power_law, f[fit_mask], t[fit_mask], sigma=err[fit_mask], absolute_sigma=True, p0=p0, maxfev=10000)
        A, n = popt
        se = np.sqrt(np.diag(pcov))
        print(f"\nAmplitude = {amp:.2f}")
        print(f"A = {A:.5f} ± {se[0]:.5f}")
        print(f"n = {n:.5f} ± {se[1]:.5f}")

        x = np.linspace(20, 500, 500)
        plt.errorbar(freqs[mask][idx], settle_mean[mask][idx], yerr=settle_std[mask][idx], fmt='.',
                     capsize=3, label=f"Amp = {amp:.2f}")
        plt.plot(x, power_law(x, *popt), 'r-', linewidth=1.5, label="fit")
    plt.xlabel("Frequency (Hz)")
    plt.ylabel("Settling time (s)")
    plt.legend()
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--folder", required=True)
    parser.add_argument("--tstart", type=float, default=0.0)
    parser.add_argument("--tend", type=float, default=6.0)

    args = parser.parse_args()
    freqs, amps, settle_mean, settle_std= load_settling_time(args.folder, args.tstart, args.tend, 0.01)
    plot_settling_time(freqs, amps, settle_mean, settle_std)
