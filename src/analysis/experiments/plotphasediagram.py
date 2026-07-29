'''
plotting phase diagram
'''
from binascii import a2b_qp

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.colors as colors
from matplotlib.colors import to_rgba



def func(x, a, b, c, d):
    return a*x**3 + b*x**2 + c*x + d

def gain_model(f):
    if f < 80:
        return func(f, a1, b1, c1, d1)
    elif f < 400:
        return func(f, a2, b2, c2, d2)
    else:
        return func(f, a3, b3, c3, d3)


# coefficients of fitted polynomial (d=3) (15-80Hz)
a1 = 2.230802e-08
b1 = 2.184277e-07
c1 = 1.895289e-04
d1 = -2.187918e-03

# coefficients of fitted polynomial (d=3) (80-400Hz)
a2 = 2.073737e-08
b2 = -1.342443e-05
c2 = 4.790013e-03
d2 = -3.097901e-01

# coefficients of fitted polynomial (d=3) (400Hz above)
a3 = -2.666146e-06
b3 =  3.456943e-03
c3 = -1.480129e+00
d3 =  2.103725e+02


if __name__ == "__main__":
    freq = np.linspace(15, 500, 500)
    amp = np.linspace(0.01, 0.5, 500)
    F, A = np.meshgrid(freq, amp)
    M = np.vectorize(gain_model)(F)
    Z = M * A
    fig, ax = plt.subplots(figsize=(8, 5))
    cmap = plt.cm.coolwarm.copy()
    cmap.set_under('white')
    cmap.set_over('white')
    norm = colors.Normalize(vmin=0.05, vmax=0.70)
    pcm = plt.pcolormesh(F, A, Z, shading='auto', cmap=cmap, norm=norm)

    amp_pts = np.array([0.10, 0.20, 0.30, 0.40, 0.50])
    freq_pts = np.array([15, 32, 35, 86, 180])
    coeff = np.polyfit(amp_pts, freq_pts, 3)
    amp_smooth = np.linspace(0.10, 0.50, 500)
    freq_smooth = np.polyval(coeff, amp_smooth)

    ax.fill_betweenx(amp_smooth, 15, freq_smooth, color='white')
    plt.colorbar(pcm, label='Expected RMS')
    plt.xlabel("Frequency (Hz)")
    plt.ylabel("Commanded Amplitude")

    plt.tight_layout()
    plt.show()


