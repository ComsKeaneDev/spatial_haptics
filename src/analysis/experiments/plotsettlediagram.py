'''
plot settle diagram
'''

import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import interp1d
from matplotlib.colors import LogNorm

# for commanded amp = 0.01
n0 = 0.68151
A0 = 0.85119

# for commanded amp = 0.02
n1 = 0.81099
A1 = 1.74199

# for commanded amp = 0.05
n2 = 0.88176
A2 = 2.91871

# for commanded amp = 0.1
n3 = 0.98392
A3 = 5.44552

# for commanded amp = 0.2
n4 = 1.04524
A4 = 7.16153

# for commanded amp = 0.3
n5 = 0.8811
A5 = 3.3297

# for commanded amp = 0.4
n6 = 1.04158
A6 = 6.73484

# for commanded amp = 0.5
n7 = 0.7384
A7 = 2.09265

def func(x, a, n):
    return  a * x**(-n)



amps = np.array([0.01, 0.02, 0.05, 0.10, 0.20, 0.30, 0.40, 0.50])

A = np.array([A0, A1, A2, A3, A4, A5, A6, A7])
n = np.array([n0, n1, n2, n3, n4, n5, n6, n7])


# Existing code
freq = np.linspace(17, 500, 500)
T = np.zeros((len(amps), len(freq)))

for i in range(len(amps)):
    T[i, :] = func(freq, A[i], n[i])

amps_dense = np.linspace(0.01, 0.50, 200)
T_dense = np.zeros((len(amps_dense), len(freq)))

for j in range(len(freq)):
    f = interp1d(amps, T[:, j], kind='linear', bounds_error=False, fill_value='extrapolate')
    T_dense[:, j] = f(amps_dense)

# Plot
F, AMP = np.meshgrid(freq, amps_dense)

plt.figure(figsize=(8,5))

pcm = plt.pcolormesh(F, AMP, T_dense, shading='auto', cmap='plasma')

plt.colorbar(label='Settling time (s)')
plt.xlabel('Frequency (Hz)')
plt.ylabel('Commanded amplitude')
plt.tight_layout()
plt.show()