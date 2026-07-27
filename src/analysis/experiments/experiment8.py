"""
Pressure sensor testing
"""
import numpy as np
import matplotlib.pyplot as plt


data = np.loadtxt("data_pressure/mass_measurement2.csv", delimiter=",", skiprows=1, usecols=(1,3,4,5,6,7))
data = np.transpose(data)

mass = data[0] / 1000 # kg
diameter = 0.013 / 2
pressure = mass * 9.8 / (diameter**2 * np.pi) / 1000 #kPa
force_std = 0.1
voltage_mean = np.mean(data[1:], axis=0)
voltage_std = np.std(data[1:], axis=0)

# the first five data points seems to be linear
pressure_linear = pressure[0:5]
voltage_linear = voltage_mean[0:5]
m,b = np.polyfit(pressure_linear, voltage_linear, 1)

plt.figure(figsize=(8,5))
plt.errorbar(pressure, voltage_mean, xerr= force_std, yerr=voltage_std, fmt='.')
plt.xlabel("Pressure (kPa)")
plt.ylabel("Sensor Output (a.u.)")
plt.show()

x= np.linspace(-b/m, np.max(pressure_linear), 100)
plt.errorbar(pressure_linear, voltage_linear, xerr= force_std, yerr=voltage_std[0:5], fmt='.')
plt.xlabel("Pressure (kPa)")
plt.ylabel("Sensor Output (a.u.)")
plt.plot( x, m*x+b, '--r')
plt.show()
print(f"Slope: {m:.2f}")
print(f"intercept: {b:.2f}")


