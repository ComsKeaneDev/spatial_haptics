"""
Envelop Analysis (Hilbert Transform) over frequencies (old version but keeps it for now)
"""

from src.analysis.analysis import analyse_HT
import matplotlib.pyplot as plt
import argparse
import numpy as np
from scipy.signal import find_peaks
import re
import os

def extract_amplitude_from_foldername(folder_name):
    match = re.search(r"amp(\d+)", folder_name)
    if match:
        return float(match.group(1))/ 10.0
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

def find_overshoot(peaks, envelope_peaks, fs, search_time=1.0):
    search_idx = np.where(peaks / fs <= search_time)[0]
    overshoot_idx = search_idx[np.argmax(envelope_peaks[search_idx])]
    return overshoot_idx

def compute_delta(envelope_peaks, window=20):
    moving_mean = np.convolve(envelope_peaks, np.ones(window) / window, mode="valid")
    delta = np.abs(np.diff(moving_mean))
    return moving_mean, delta

def estimate_threshold(delta, samples=20):
    mid = len(delta) // 2
    region = delta[mid - samples // 2 : mid + samples // 2]
    threshold = np.mean(region) + 2 * np.std(region)
    return threshold


def find_steady_state(delta, overshoot_idx, threshold, window=20, consecutive=20):
    for i in range(overshoot_idx, len(delta) - consecutive):
        if np.all(delta[i:i+consecutive] < threshold):
            return i + window // 2
    return None


def find_unsteady_duration(peaks, envelope_peaks, fs, window=20, consecutive=20):
    moving_mean, delta = compute_delta(envelope_peaks, window)
    threshold = estimate_threshold(delta)
    overshoot_idx = find_overshoot(peaks, envelope_peaks, fs)
    steady_start = find_steady_state(delta, overshoot_idx, threshold, window, consecutive)
    settle_time = (peaks[steady_start] - peaks[overshoot_idx]) / fs
    return settle_time

def load_settling_time(parent_folder, tstart, tend):
    frequencies = []
    settling_times = []
    amp = None
    for subfolder in os.listdir(parent_folder):
        freq = extract_frequency_from_foldername(subfolder)
        amp = extract_amplitude_from_foldername(subfolder)
        if freq is None or amp is None:
            continue
        folder_path = os.path.join(parent_folder, subfolder)
        wav_files = [f for f in os.listdir(folder_path) if f.lower().endswith(".wav")]

        if len(wav_files) == 0:
            print(f"No wav file found in {folder_path}")
            continue
        wav_path = os.path.join(folder_path, wav_files[0])
        settle_time = analyse_settling_time(wav_path, freq, tstart, tend)
        settling_times.append(settle_time)
        frequencies.append(freq)
    return frequencies, settling_times, amp


def analyse_settling_time(folder, command_freq, tstart, tend):
    result = analyse_HT(folder, tstart, tend)
    envelope = result["envelope"]
    fs = result["fs"]
    peaks, envelope_peaks = find_peak_envelope(envelope, fs, command_freq)
    return find_unsteady_duration(peaks, envelope_peaks, fs)


def plot_settling_time(frequencies, settling_times, amp):
    idx = np.argsort(frequencies)
    frequencies = np.array(frequencies)[idx]
    settling_times = np.array(settling_times)[idx]
    plt.figure(figsize=(6,4))
    plt.plot(frequencies, settling_times, ".")
    plt.xlabel("Frequency (Hz)")
    plt.ylabel("Settling time (s)")
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--folder", required=True)
    #parser.add_argument("--plot", action="store_true")
    parser.add_argument("--tstart", type=float, default=0.0)
    parser.add_argument("--tend", type=float, default=6.0)
    #parser.add_argument("--duration", type=float, default=0.05)
    #parser.add_argument("--commanded_freq", type=float, required=True, help="Commanded vibration frequency (Hz)")

    args = parser.parse_args()
    frequencies, settling_times, amp = load_settling_time(args.folder, args.tstart, args.tend)
    print(settling_times)
    plot_settling_time(frequencies, settling_times, amp)