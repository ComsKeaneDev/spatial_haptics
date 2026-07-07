import matplotlib.pyplot as plt
import numpy as np 
from scipy import signal
from .fft import FFT
from scipy.optimize import curve_fit


def plot_time_series(data, fs, t0, filename, save=False):
    time= np.arange(len(data)) / fs +t0
    plt.figure(figsize=(12,4))
    plt.plot(time, data)
    plt.xlabel("Time (s)")
    plt.ylabel("Amplitude")
    if save:
        plt.savefig(filename, dpi=300)
        plt.close()
    else:
        plt.show()

def plot_FFT(data, fs, cutoff_freq=800):
    xf, yf = FFT(data, fs)
    mask = xf <= cutoff_freq
    plt.figure(figsize=(12,4))
    plt.plot(xf[mask], yf[mask])
    plt.show()

def plot_spectrogram(data, fs, filename=None, cutoff_freq=10000, save=False):
    f, t, Sxx = signal.spectrogram(
        data,
        fs=fs,
        nperseg=256,
        noverlap=128
    )
    mask = f <= cutoff_freq
    f = f[mask]
    Sxx = Sxx[mask]
    plt.figure(figsize=(12,4))
    plt.imshow(
        10*np.log10(Sxx + 1e-12),
        aspect='auto',
        origin='lower',
        extent=[t.min(), t.max(), f.min(), f.max()]
    )
    plt.ylabel("Freq (Hz)")
    plt.xlabel("Time (s)")
    plt.colorbar(label="Power (dB)")
    if save:
        plt.savefig(filename, dpi=300)
        plt.close()
    else:
        plt.show()

def gaussian(x, A, mu, sigma):
    return A * np.exp(-(x - mu) ** 2 / (2 * sigma ** 2))

# Gaussian fit is not suitable
# def fit_peak_frequency(xf, yf, peak_freq, window = 5):
#     mask = ((xf >= peak_freq - window) & (xf <= peak_freq + window))
#     xf_fit = xf[mask]
#     yf_fit = yf[mask]
#     initial_guess = [np.max(yf_fit), peak_freq, 1.0]
#     try:
#         popt, pcov = curve_fit(gaussian, xf_fit, yf_fit, p0=initial_guess, maxfev=10000)
#         f_fit = popt[1]
#         f_err = np.sqrt(pcov[1,1])
#         return f_fit, f_err
#     except RuntimeError:
#         print(f"Gaussian fit failed for {peak_freq}")
#         return peak_freq, np.nan

def fit_peak_frequency(xf, yf, peak_freq, window=5):
    mask = (xf >= peak_freq - window) & (xf <= peak_freq + window)
    xf_fit = xf[mask]
    yf_fit = yf[mask]
    k = np.argmax(yf_fit)
    alpha = yf_fit[k - 1]
    beta  = yf_fit[k]
    gamma = yf_fit[k + 1]
    denom = alpha - 2 * beta + gamma
    if np.abs(denom) < 1e-15:
        return xf_fit[k], np.nan
    delta = 0.5 * (alpha - gamma) / denom
    df = xf_fit[1] - xf_fit[0]
    f_fit = xf_fit[k] + delta * df
    amp_fit = beta - 0.25 * (alpha - gamma) * delta
    #f_err = abs(df * (1 - abs(delta)))
    f_err = df / 2
    return f_fit, f_err, amp_fit
