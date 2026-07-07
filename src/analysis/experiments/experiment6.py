"""
Short Time Fourier Transform and Spectrum
"""

from src.analysis.wav_io import read_wav
from src.analysis.fft import extract_time_window
import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import stft
import argparse

def plot_spectrum_FT(filename, tstart, tend, upper=300):
    data, meta = read_wav(filename)
    fs = meta["sample_rate"]
    data = extract_time_window(data, fs, tstart, tend)
    f, t, Sxx = stft(data, fs=fs, window='hann', nperseg=38400, noverlap=28800)  # 75% of overlap
    # 38400 = 48000 * 0.8
    mask = f <= upper
    f_plot = f[mask]
    Sxx_plot = Sxx[mask, :]
    Sxx_norm = Sxx_plot / np.max(Sxx_plot, axis=0, keepdims=True)  # normalised
    # plot spectrum
    plt.figure(figsize=(10, 5))
    plt.pcolormesh(t, f_plot, 20 * np.log10(np.abs(Sxx_norm) + 1e-12), shading='gouraud')
    plt.xlabel("Time (s)")
    plt.ylabel("Frequency (Hz)")
    plt.colorbar(label="Magnitude (a.u.)")
    plt.show()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--folder", required=True)
    parser.add_argument("--tstart", type=float, default=0.0)
    parser.add_argument("--tend", type=float, default=6.0)

    args = parser.parse_args()
    #plot_spectrum_FT(args.folder, args.tstart, args.tend)
    # figure out what I want

