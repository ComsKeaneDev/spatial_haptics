"""
Parity plot for measured amplitude over frequencies
Add 3D plot here
"""

from src.analysis.analysis import analyse_folder
import argparse
import os
import re
import matplotlib.pyplot as plt
import numpy as np
from scipy.interpolate import griddata
import plotly.graph_objects as go


# def extract_amplitude_from_foldername(folder_name):
#     match = re.search(r"amp(\d+(?:\.\d+)?)", folder_name)
#     if match:
#         return float(match.group(1)) / 10
#     return None

def extract_amplitude_from_foldername(folder_name):
    match = re.search(r"amp_(\d+(?:\.\d+)?)", folder_name)
    if match:
        return float(match.group(1))
    return None

def extract_frequency_from_foldername(folder_name):
    match = re.search(r"(\d+(?:\.\d+)?)Hz", folder_name)
    if match:
        return float(match.group(1))
    return None


# def load_data(root_folder, tstart, tend):
#     frequencies = []
#     amplitudes = []
#     rms_mean = []
#     rms_std = []
#     for freq_folder in os.listdir(root_folder):
#         freq = extract_frequency_from_foldername(freq_folder)
#         if freq is None or freq <= 15:
#             continue
#         freq_path = os.path.join(root_folder, freq_folder)
#         for amp_folder in os.listdir(freq_path):
#             amp = extract_amplitude_from_foldername(amp_folder)
#             if amp is None:
#                 continue
#             amp_path = os.path.join(freq_path, amp_folder)
#             result = analyse_folder(amp_path, freq, tstart, tend)
#             frequencies.append(freq)
#             amplitudes.append(amp)
#             rms_mean.append(result["rms_mean"])
#             rms_std.append(result["rms_std"])
#     return frequencies, amplitudes, rms_mean, rms_std

def load_data(root_folder, tstart, tend):
    frequencies = []
    amplitudes = []
    rms_mean = []
    rms_std = []

    for freq_folder in os.listdir(root_folder):
        freq = extract_frequency_from_foldername(freq_folder)
        if freq is None or freq <= 15:
            continue
        freq_path = os.path.join(root_folder, freq_folder)
        for amp_folder in os.listdir(freq_path):
            amp = extract_amplitude_from_foldername(amp_folder)
            if amp is None:
                continue
            amp_path = os.path.join(freq_path, amp_folder)
            result = analyse_folder(
                amp_path,
                freq,
                tstart,
                tend,
            )
            frequencies.append(freq)
            amplitudes.append(amp)
            rms_mean.append(result["rms_mean"])
            rms_std.append(result["rms_std"])
    return frequencies, amplitudes, rms_mean, rms_std

# def plot_all(folders, tstart, tend):
#     plt.figure(figsize=(10, 6))
#     for parent_folder in folders:
#         freqs, rms_mean, rms_std, amp = load_data(parent_folder, tstart, tend)
#         idx = np.argsort(freqs)
#         freqs = np.array(freqs)[idx]
#         rms_mean = np.array(rms_mean)[idx]
#         rms_std = np.array(rms_std)[idx]
#         gain = rms_mean / amp
#         gain_std = rms_std / amp
#         plt.errorbar(freqs, gain, yerr=gain_std, fmt='.', capsize=3, label=f"AMP = {amp:.2f}")
#     plt.xlabel("Commanded Frequency (Hz)")
#     plt.ylabel("RMS / Commanded Amplitude")
#     plt.grid(True)
#     plt.legend(loc="upper left")
#     plt.tight_layout()
#     plt.show()

def plot_all(root_folder, tstart, tend):
    freqs, amps, rms_mean, rms_std = load_data(
        root_folder,
        tstart,
        tend,
    )
    freqs = np.array(freqs)
    amps = np.array(amps)
    rms_mean = np.array(rms_mean)
    rms_std = np.array(rms_std)
    plt.figure(figsize=(10,6))
    for amp in np.unique(amps):
        mask = amps == amp
        f = freqs[mask]
        gain = rms_mean[mask] / amp
        gain_std = rms_std[mask] / amp
        idx = np.argsort(f)
        plt.errorbar(
            f[idx],
            gain[idx],
            yerr=gain_std[idx],
            fmt='.',
            capsize=3,
            label=f"AMP = {amp:.2f}"
        )
    plt.xlabel("Commanded Frequency (Hz)")
    plt.ylabel("RMS / Command Amplitude")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.show()

# def plot_all_3D(folders, tstart, tend):
#     freq_all = []
#     amp_all = []
#     gain_all = []
#     for parent_folder in folders:
#         freqs, rms_mean, rms_std, amp = load_data(parent_folder, tstart, tend)
#         freq_all.extend(freqs)
#         amp_all.extend(np.full(len(freqs), amp))
#         gain_all.extend(rms_mean)
#     freq_all = np.array(freq_all)
#     amp_all = np.array(amp_all)
#     gain_all = np.array(gain_all)
#     freq_grid = np.linspace(freq_all.min(), freq_all.max(), 200)
#     amp_grid = np.linspace(amp_all.min(), amp_all.max(), 100)
#     F, A = np.meshgrid(freq_grid, amp_grid)
#     G = griddata((freq_all, amp_all), gain_all,(F, A), method="linear")
#     fig = go.Figure()
#     fig.add_surface(x=F, y=A, z=G, colorscale="Viridis", opacity=0.9)
#     fig.add_scatter3d(x=freq_all, y=amp_all, z=gain_all, mode="markers", marker=dict(size=3, color="red"),name="Measurements")
#     fig.update_layout(scene=dict(xaxis_title="Frequency (Hz)", yaxis_title="Command Amplitude", zaxis_title="Gain"),
#         width=900, height=700)
#     fig.show()

def plot_all_3D(root_folder, tstart, tend):
    freq_all, amp_all, rms_mean, rms_std = load_data(
        root_folder,
        tstart,
        tend,
    )
    freq_all = np.array(freq_all)
    amp_all = np.array(amp_all)
    rms_mean = np.array(rms_mean)
    freq_grid = np.linspace(freq_all.min(), freq_all.max(), 200)
    amp_grid = np.linspace(amp_all.min(), amp_all.max(), 100)
    F, A = np.meshgrid(freq_grid, amp_grid)
    G = griddata(
        (freq_all, amp_all),
        rms_mean,
        (F, A),
        method="linear"
    )

    fig = go.Figure()
    fig.add_surface(x=F, y=A, z=G, colorscale="Viridis", opacity=0.9)
    fig.add_scatter3d(x=freq_all, y=amp_all, z=rms_mean, mode="markers", marker=dict(size=3, color="red"), name="Measurements")
    fig.update_layout(
        scene=dict(xaxis_title="Frequency (Hz)", yaxis_title="Commanded Amplitude", zaxis_title="RMS"),
        width=900,
        height=700
    )
    fig.show()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    #parser.add_argument("--parent_folders", nargs="+", help="Path to the directory containing frequency subfolders")
    parser.add_argument("--parent_folder", type=str)
    parser.add_argument("--tstart", type=float, default=3)
    parser.add_argument("--tend", type=float, default=10)

    args = parser.parse_args()
    print(args.parent_folder)
    #plot_all(args.parent_folder, args.tstart, args.tend)
    plot_all_3D(args.parent_folder, args.tstart, args.tend)
