"""
Parity plot for commanded and measured amplitude
"""

from src.analysis.analysis import analyse_folder
import argparse
import os
import re
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import curve_fit


def extract_amplitude_from_foldername(folder_name):
    match = re.search(r"amp_(\d+(?:\.\d+)?)", folder_name)
    if match:
        return float(match.group(1))
    return None

def frf(f, K, fn, zeta):
    r = f / fn
    return K / np.sqrt((1 - r**2)**2 + (2*zeta*r)**2)

# def frf(f, K, fn, zeta):
#     r = f / fn
#     return K * r / np.sqrt((1-r**2)**2 + (2*zeta*r)**2)

def run_analysis(parent_folder, tstart, tend):
    commanded_amplitudes = []
    measured_rms = []
    std_rms = []
    subfolders = os.listdir(parent_folder)
    if not subfolders:
        print(f"No subfolders found in {parent_folder}")
        return
    for subfolder in subfolders:
        actual_amp = extract_amplitude_from_foldername(subfolder)
        if actual_amp is None:
            continue
        folder_path = os.path.join(parent_folder, subfolder)
        if not os.path.isdir(folder_path):
            continue
        try:
            result = analyse_folder(folder_path, actual_amp, tstart, tend)
            commanded_amplitudes.append(actual_amp)
            measured_rms.append(result["rms_mean"])
            std_rms.append(result["rms_std"])
        except Exception as e:
            print(f"Error processing folder {subfolder}: {e}")
    idx = np.argsort(commanded_amplitudes)
    commanded_amplitudes = np.array(commanded_amplitudes)[idx]
    measured_rms = np.array(measured_rms)[idx]
    std_rms = np.array(std_rms)[idx]
    return commanded_amplitudes, measured_rms, std_rms


def plot_all(folders, labels, tstart, tend):
    plt.figure(figsize=(5, 5))

    for i, folder in enumerate(folders):
        command, rms, rms_std = run_analysis(folder, tstart, tend)
        slope = np.sum(command * rms) / np.sum(command**2)
        fit = slope * command
        plt.errorbar(command, rms, yerr=rms_std, fmt='.', capsize=3, label=f"{labels[i]} Hz")
        x = np.linspace(0, command.max(), 100)
        y = slope * x
        plt.plot(x, y, color="0.5", linewidth=1.0, zorder=1)

        # R^2
        ss_res = np.sum((rms - fit) ** 2)
        ss_tot = np.sum((rms - np.mean(fit)) ** 2)
        r2 = 1 - ss_res / ss_tot
        print(f"{labels[i]:.0f} Hz: gain = {slope:.3f}, R² = {r2:.4f}")
    plt.xlabel("Commanded Amplitude (a.u.)")
    plt.ylabel("Measured RMS (a.u.)")
    plt.axis("equal")
    plt.legend()
    plt.tight_layout()
    plt.show()

def plot_individual(folders, labels, tstart, tend):
    for folder, label in zip(folders, labels):
        fig, ax = plt.subplots(figsize=(5, 5))
        command, rms, rms_std = run_analysis(folder, tstart, tend)
        mask = command <= 0.5
        command_fit = command[mask]
        rms_fit = rms[mask]

        slope = np.sum(command_fit * rms_fit) / np.sum(command_fit**2)
        fit = slope * command_fit

        # R^2
        ss_res = np.sum((rms_fit - fit)**2)
        ss_tot = np.sum((rms_fit - np.mean(rms_fit))**2)
        r2 = 1 - ss_res / ss_tot

        npts = len(command_fit)
        slope_se = np.sqrt(np.sum((rms_fit - fit)**2) / ((npts - 1) * np.sum(command_fit**2)))
        ax.errorbar(command, rms, yerr=rms_std, fmt='.', markersize=5, capsize=3)
        x = np.linspace(0, command.max(), 100)
        ax.plot(x, slope * x, color='0.6', linewidth=1)
        display_se = max(round(slope_se, 2), 0.01)
        display_r2 = min(round(r2, 2), 0.99)

        ax.set_xlabel("Commanded Amplitude (a.u.)")
        ax.set_ylabel("Measured RMS (a.u.)")
        ax.text(0.05,0.95,
            f"Slope = {slope:.2f} ± {display_se:.2f}\n$R^2$ = {display_r2:.2f}",
            transform=ax.transAxes,
            fontsize=10,
            va='top',
            bbox=dict(facecolor='white', alpha=0.8, edgecolor='none'))
        ax.set_ylim(-0.02, 0.5)
        plt.tight_layout()
        plt.show()
        print(f"{label} Hz: gain = {slope:.3f} ± {slope_se:.3f}, R² = {r2:.4f}")


def plot_gain(root_folder, tstart, tend):
    freq = []
    gain = []
    gain_err = []

    for folder in sorted(os.listdir(root_folder)):
        folder_path = os.path.join(root_folder, folder)
        if not os.path.isdir(folder_path):
            continue
        if not folder.endswith("Hz"):
            continue
        command, rms, rms_std = run_analysis(folder_path, tstart, tend)
        slope = np.sum(command * rms) / np.sum(command**2)
        fit = slope * command
        n = len(command)
        slope_se = np.sqrt(np.sum((rms - fit)**2) / ((n - 1) * np.sum(command**2)))
        f = float(re.search(r"\d+", folder).group())
        #print(f"{f:6.0f} Hz : Gain = {slope:.4f} ± {slope_se:.4f}")
        freq.append(f)
        gain.append(slope)
        gain_err.append(slope_se)

    idx = np.argsort(freq)
    freq = np.array(freq)[idx]
    gain = np.array(gain)[idx]
    gain_err = np.array(gain_err)[idx]

    plt.figure(figsize=(7,4))
    plt.errorbar(freq, gain, yerr=gain_err, fmt='.', capsize=3)
    plt.xlabel("Frequency (Hz)")
    plt.ylabel("Gain")
    plt.tight_layout()
    plt.show()
    return (np.array(freq)[idx], np.array(gain)[idx], np.array(gain_err)[idx])

def plot_gain_fit(freq, gain, gain_err):
    #mask = (freq >= 80) & (freq <= 400)
    mask = (freq < 400)
    coeff, cov = np.polyfit(freq[mask], gain[mask], 3, cov=True)
    #x = np.linspace(80, 400, 300)
    x = np.linspace(15, 400, 200)
    y = np.polyval(coeff, x)
    pred = np.polyval(coeff, freq[mask])
    ss_res = np.sum((gain[mask] - pred)**2)
    ss_tot = np.sum((gain[mask] - np.mean(gain[mask]))**2)
    r2 = 1 - ss_res / ss_tot
    a, b, c, d = coeff
    coef_se = np.sqrt(np.diag(cov))
    sa, sb, sc, sd = coef_se
    print(f"Cubic fit R² = {r2:.4f}")
    print(f"a = {a:.6e} ± {sa:.2e}")
    print(f"b = {b:.6e} ± {sb:.2e}")
    print(f"c = {c:.6e} ± {sc:.2e}")
    print(f"d = {d:.6e} ± {sd:.2e}")
    plt.figure(figsize=(7,4))
    plt.errorbar(freq[mask], gain[mask], yerr=gain_err[mask], fmt='.', capsize=3, label="Data")
    plt.plot(x, y, 'r-', lw=2, label="Fit")
    plt.xlabel("Frequency (Hz)")
    plt.ylabel("Gain")
    plt.legend()
    plt.tight_layout()
    plt.show()

def plot_gain_fit2(freq, gain, gain_err):
    p0 = [0.3, 470, 0.05]  # initial guess
    popt, pcov = curve_fit(frf, freq, gain, p0=p0)
    #K, fn, zeta = popt
    f_fit = np.linspace(freq.min(), freq.max(), 500)
    plt.figure(figsize=(6, 4))
    plt.errorbar(freq, gain, yerr=gain_err, fmt='.', capsize=3, label="Data")
    plt.plot(f_fit, frf(f_fit, *popt), label='Harmonic oscillator')
    plt.xlabel("Frequency (Hz)")
    plt.ylabel("Gain")
    plt.legend()
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--parent_folders",  nargs="+", required= True, help="Path to the directories containing frequency subfolders")
    parser.add_argument("--tstart", type=float, default=3.0)
    parser.add_argument("--tend", type=float, default=10.0)
    parser.add_argument("--labels", nargs="+", type=float, help="Labels for each dataset (e.g. frequencies)")

    args = parser.parse_args()
    #plot_all(args.parent_folders, args.labels, args.tstart, args.tend)
    #plot_individual(args.parent_folders, args.labels, args.tstart, args.tend)
    data = plot_gain(args.parent_folders[0], args.tstart, args.tend)
    plot_gain_fit(data[0], data[1], data[2])
    #plot_gain_fit2(data[0], data[1], data[2])