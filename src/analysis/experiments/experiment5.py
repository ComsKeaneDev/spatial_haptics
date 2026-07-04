"""
Envelop Analysis (Hilbert Transform) - new version
"""

from src.analysis.analysis import analyse_HT
import matplotlib.pyplot as plt
import argparse
import numpy as np
from scipy.signal import find_peaks

window = 3

def find_peak_envelope(envelope, fs, command_frequency, plot=False):
    dis = int(fs / command_frequency)
    peaks, _ = find_peaks(envelope, distance=dis)
    time = np.arange(len(envelope)) / fs
    if plot:
        plt.figure(figsize=(8, 3))
        plt.plot(time, envelope, label="Envelope")
        plt.plot(time[peaks], envelope[peaks] , "ro", label="Peaks")
        plt.legend()
        plt.show()
    return peaks, envelope[peaks]

def compute_moving_mean(envelope_peaks):
    moving_mean = np.convolve(envelope_peaks, np.ones(window) / window, mode="valid")
    delta = np.abs(np.diff(moving_mean))
    return moving_mean, delta

def plot_derivative(time, delta, point1, point2):
    #time = peaks[window:] / fs
    plt.figure(figsize=(8, 4))
    plt.plot(time, delta)
    plt.axvline(x=point1, color='g')
    plt.axvline(x=point2, color='r')
    plt.xlabel("Time (s)")
    plt.ylabel("Derivative")
    plt.tight_layout()
    plt.show()


def find_baseline(peaks, delta, fs, start, end):
    time = peaks[window:] / fs
    baseline_idx = np.where((time >= start) & (time <= end))[0]
    baseline = delta[baseline_idx]
    return np.mean(baseline)


def search_peaks(time, delta):
    peaks, _ = find_peaks(delta, prominence=np.max(delta)*0.2)
    # plt.plot(time, delta)
    # plt.plot(time[peaks], delta[peaks], 'x')
    # plt.show()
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


def plot_HT(envelope, frequency):
    time = np.arange(len(envelope)) / fs
    plt.figure(figsize=(8, 4))
    plt.plot(time, envelope)
    plt.ylabel("Envelope")
    plt.tight_layout()

    time_freq = time[:-1]
    plt.figure(figsize=(8, 4))
    plt.plot(time_freq, frequency)
    plt.xlabel("Time (s)")
    plt.ylabel("Frequency (Hz)")
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--folder", required=True)
    parser.add_argument("--plot", action="store_true")
    parser.add_argument("--tstart", type=float, default=0.0)
    parser.add_argument("--tend", type=float, default=6.0)
    parser.add_argument("--duration", type=float, default=0.05)
    parser.add_argument("--commanded_freq", type=float, required=True, help="Commanded vibration frequency (Hz)")

    args = parser.parse_args()

    result = analyse_HT(args.folder, args.tstart, args.tend)
    envelope = result["envelope"]
    phase = result["phase"]
    frequency= result["instantaneous_frequency"]
    fs = result["fs"]

    plot_HT(envelope, frequency)

### Do not touch
    peaks, envelope_peaks = find_peak_envelope(envelope, fs, args.commanded_freq, plot=args.plot)
    moving_mean, delta= compute_moving_mean(envelope_peaks)

    baseline1 = find_baseline(peaks, delta, fs, 0.3, 0.8)
    baseline2 = find_baseline(peaks, delta, fs, 3, 8)
    time = peaks[window:] / fs
    peak_candidates, _ = search_peaks(time, delta)
    point_start= find_settle_start(peak_candidates, delta, baseline1)
    point_end= find_settle_end(peak_candidates, delta, baseline2)
    search_peaks(time, delta)

    print("Point1: ",  time[point_start])
    print("Point2: ",  time[point_end])

    print("settle time", time[point_end]-time[point_start])
    plot_derivative(time, delta, time[point_start], time[point_end])
###
