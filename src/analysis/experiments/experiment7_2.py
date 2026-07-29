"""
Spectral fidelity
"""
import re
import argparse
from src.analysis.analysis import analyse_folder
import matplotlib.pyplot as plt
import os
import numpy as np

def extract_frequency_from_foldername(folder_name):
    match = re.search(r"(\d+(?:\.\d+)?)", folder_name)
    if match:
        return float(match.group(1))
    return None

def extract_amplitude_from_foldername(folder_name):
    match = re.search(r"amp_(\d+(?:\.\d+)?)", folder_name)
    if match:
        return float(match.group(1))
    return None

def run_analysis(parent_folder, tstart, tend):
    frequencies = []
    amplitudes = []
    thd_mean = []
    thd_std = []
    for freq_folder in os.listdir(parent_folder):
        freq = extract_frequency_from_foldername(freq_folder)
        if freq is None:
            continue
        freq_path = os.path.join(parent_folder, freq_folder)
        if not os.path.isdir(freq_path):
            continue
        for amp_folder in os.listdir(freq_path):
            amp = extract_amplitude_from_foldername(amp_folder)
            if amp is None:
                continue
            amp_path = os.path.join(freq_path, amp_folder)
            if not os.path.isdir(amp_path):
                continue
            try:
                result = analyse_folder(amp_path, freq, tstart, tend)
                frequencies.append(freq)
                amplitudes.append(amp)
                thd_mean.append(result["thd_mean"])
                thd_std.append(result["thd_std"])
            except Exception as e:
                print(f"Error processing {amp_path}: {e}")
    return (np.array(frequencies), np.array(amplitudes), np.array(thd_mean), np.array(thd_std))


def plot_all(folder, tstart, tend):
    freq, amp, thd, thd_std = run_analysis(folder, tstart, tend)
    plt.figure(figsize=(10, 6))
    for a in np.unique(amp):
        mask = amp == a
        idx = np.argsort(freq[mask])
        plt.errorbar(freq[mask][idx], 100 * thd[mask][idx], yerr=100 * thd_std[mask][idx], fmt='.-',
                     capsize=3, label=f"Amp = {a:.2f}")
    #plt.axhline(5, color='r', linestyle='--', label='5%')
    plt.xlabel("Commanded Frequency (Hz)")
    plt.ylabel("THD (%)")
    plt.ylim(0, 10)
    plt.legend()
    plt.tight_layout()
    plt.show()

def plot_individual(folder, tstart, tend, selected_amp):
    freq, amp, thd, thd_std = run_analysis(folder, tstart, tend)
    mask = np.isclose(amp, selected_amp)
    idx = np.argsort(freq[mask])
    f = freq[mask][idx]
    y = 100 * thd[mask][idx]
    err = 100 * thd_std[mask][idx]
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.errorbar(f, y, yerr=err, fmt='.', linewidth=1, markersize=4, capsize=3, label=f"Data")
    ax.axhline(5, color='red', linestyle='--', linewidth=1.2, label='5% limit')
    ax.set_ylim(top= 100)
    ax.set_xlabel("Commanded Frequency (Hz)")
    ax.set_ylabel("THD (%)")
    ax.legend()
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--folder", required=True)
    parser.add_argument("--tstart", type=float, default=3.0)
    parser.add_argument("--tend", type=float, default=10.0)
    args = parser.parse_args()

    #plot_all(args.folder, args.tstart, args.tend)
    plot_individual(args.folder, args.tstart, args.tend, 0.2)
