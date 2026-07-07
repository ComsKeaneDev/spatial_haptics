"""
Envelop Analysis (Hilbert Transform) over frequencies (new version)
"""

from src.analysis.analysis import analyse_HT
import matplotlib.pyplot as plt
import argparse
import numpy as np
from scipy.signal import find_peaks
import re
import os

window = 3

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


# def load_settling_time(parent_folder, tstart, tend):
#     frequencies = []
#     settling_times = []
#     amp = None
#     for subfolder in os.listdir(parent_folder):
#         freq = extract_frequency_from_foldername(subfolder)
#         amp = extract_amplitude_from_foldername(subfolder)
#         if freq is None or amp is None:
#             continue
#         folder_path = os.path.join(parent_folder, subfolder)
#         wav_files = sorted(f for f in os.listdir(folder_path) if f.lower().endswith(".wav"))
#
#         if len(wav_files) == 0:
#             print(f"No wav file found in {folder_path}")
#             continue
#         wav_path = os.path.join(folder_path, wav_files[0])
#         settle_time = analyse_settling_time(wav_path, freq, tstart, tend)
#         settling_times.append(settle_time)
#         frequencies.append(freq)
#     return frequencies, settling_times, amp

def load_settling_time(parent_folder, tstart, tend):
    frequencies = []
    settling_mean = []
    settling_std = []
    amp = None
    for subfolder in os.listdir(parent_folder):
        freq = extract_frequency_from_foldername(subfolder)
        amp = extract_amplitude_from_foldername(subfolder)
        if freq is None or amp is None:
            continue
        folder_path = os.path.join(parent_folder, subfolder)
        if not os.path.isdir(folder_path):
            continue
        wav_files = sorted(
            f for f in os.listdir(folder_path)
            if f.lower().endswith(".wav")
        )
        if len(wav_files) == 0:
            print(f"No wav files found in {folder_path}")
            continue
        settle_times = []
        for wav in wav_files:
            wav_path = os.path.join(folder_path, wav)
            settle_times.append(
                analyse_settling_time(wav_path, freq, tstart, tend)
            )
        frequencies.append(freq)
        settling_mean.append(np.mean(settle_times))
        settling_std.append(np.std(settle_times, ddof=1))
    return frequencies, settling_mean, settling_std, amp


def plot_settling_time(frequencies, settle_times, settle_std, amp):
    idx = np.argsort(frequencies)
    frequencies = np.array(frequencies)[idx]
    settling_times = np.array(settle_times)[idx]
    # mask = frequencies < 110
    # frequencies = frequencies[mask]
    # settling_times = settling_times[mask]
    plt.figure(figsize=(6,4))
    #plt.plot(frequencies, np.log(settling_times), ".")
    plt.errorbar(freqs, np.log(settle_mean), yerr=settle_std, fmt='.',capsize=3, label=f"Amp = {amp:.2f}")
    plt.xlabel("Frequency (Hz)")
    plt.ylabel("Settle time (s)")
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--folder", required=True)
    parser.add_argument("--tstart", type=float, default=0.0)
    parser.add_argument("--tend", type=float, default=6.0)

    args = parser.parse_args()
    #frequencies, settling_times, amp = load_settling_time(args.folder, args.tstart, args.tend)
    freqs, settle_mean, settle_std, amp = load_settling_time(args.folder, args.tstart, args.tend)
    plot_settling_time(freqs, settle_mean, settle_std, amp)

    #plot_settling_time(frequencies, settling_times, amp)
    # for i in range(len(settle_times)):
    #     print(freqs[i], settle_times[i])