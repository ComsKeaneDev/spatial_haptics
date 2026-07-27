"""
Spectral fidelity
"""
import re
import argparse
from src.analysis.wav_io import read_wav
from src.analysis.fft import FFT, extract_time_window
from src.analysis.features import find_candidate_peaks, merge_peaks
from src.analysis.plotting import  fit_peak_frequency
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
    match = re.search(r"amp(\d+(?:\.\d+)?)", folder_name)
    if match:
        return float(match.group(1)) / 10.0
    return None


def run_analysis(parent_folder, tstart, tend):
    frequencies= []
    thd_mean = []
    thd_std = []
    subfolders = os.listdir(parent_folder)
    if not subfolders:
        print(f"No subfolders found in {parent_folder}")
        return
    for subfolder in subfolders:
        freq = extract_frequency_from_foldername(subfolder)
        if freq is None:
            continue
        folder_path = os.path.join(parent_folder, subfolder)
        if not os.path.isdir(folder_path):
            continue
        try:
            result = analyse_folder(folder_path, freq, tstart, tend)
            frequencies.append(freq)
            thd_mean.append(result["thd_mean"])
            thd_std.append(result["thd_std"])
        except Exception as e:
            print(f"Error processing folder {subfolder}: {e}")
    idx = np.argsort(frequencies)
    frequencies = np.array(frequencies)[idx]
    measured_thd = np.array(thd_mean)[idx]
    std_thd = np.array(thd_std)[idx]
    return frequencies, measured_thd, std_thd

def plot_all(folder, tstart, tend):
    plt.figure(figsize=(10,6))
    freq, thd, thd_std = run_analysis(folder, tstart, tend)
    plt.errorbar(freq, 100*thd, yerr=100*thd_std, fmt='.', capsize=3)
    plt.axhline(y=5, color='r', linestyle='-')
    plt.xlabel("Commanded Frequency (Hz)")
    plt.ylabel("Harmonic Energy Ratio")
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--folder", required=True)
    #parser.add_argument("--actual_frequency", type= float, required=True)
    parser.add_argument("--tstart", type=float, default=2.0)
    parser.add_argument("--tend", type=float, default=10.0)
    args = parser.parse_args()

    plot_all(args.folder, args.tstart, args.tend)

