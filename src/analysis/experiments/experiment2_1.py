"""
Parity plot for commanded and measured frequencies
"""

from src.analysis.analysis import analyse_folder
import argparse
import os
import re
import matplotlib.pyplot as plt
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
    commanded_frequencies = []
    measured_mean = []
    measured_std = []

    subfolders = os.listdir(parent_folder)
    if not subfolders:
        print(f"No subfolders found in {parent_folder}")
        return

    for subfolder in subfolders:
        actual_freq = extract_frequency_from_foldername(subfolder)
        if actual_freq is None:
            print(f"Skipping folder {subfolder}")
            continue
        folder_path = os.path.join(parent_folder, subfolder)
        if not os.path.isdir(folder_path):
            continue
        try:
            result = analyse_folder(folder_path, actual_freq, tstart, tend)
            commanded_frequencies.append(actual_freq)
            measured_mean.append(result["frequency_mean"])
            measured_std.append(result["frequency_std"])

        except Exception as e:
            print(f"Error processing folder {subfolder}: {e}")

    idx = np.argsort(commanded_frequencies)
    commanded_frequencies = np.array(commanded_frequencies)[idx]
    measured_mean = np.array(measured_mean)[idx]
    measured_std = np.array(measured_std)[idx]
    return commanded_frequencies, measured_mean, measured_std


def plot_all(folders, tstart, tend):
    plt.figure(figsize=(8,8))
    plt.plot([20,250], [20,250], 'k--', linewidth=0.5)
    amp = extract_amplitude_from_foldername(folders[0])
    for i, folder in enumerate(folders):
        command, measured_mean, measured_std  = run_analysis(folder, tstart, tend)
        plt.errorbar(command, measured_mean, yerr=measured_std, fmt='.', capsize=3, label=f"Amp = {amp:.2f}")
    plt.xlabel("Commanded Frequency (Hz)")
    plt.ylabel("Measured Frequency (Hz)")
    plt.legend(loc="upper left")
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--parent_folder", help="Path to the directory containing frequency subfolders")
    parser.add_argument("--plot_individual", action="store_true",
                        help="Analyze and print peak data for individual WAV files")
    parser.add_argument("--tstart", type=float, default=2.0)
    parser.add_argument("--tend", type=float, default=4.0)
    parser.add_argument("--parent_folders", nargs="+", help="Path to the folder containing WAV files")

    args = parser.parse_args()
    plot_all(args.parent_folders, args.tstart, args.tend)
