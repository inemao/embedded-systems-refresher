
import numpy as np
from scipy.signal import butter, sosfilt

fs = 100.0

sos = butter(
    N=4,
    Wn=(0.3, 10.0),
    btype="bandpass",
    fs=fs,
    output="sos"
)

# Test only the first biquad
b0, b1, b2, a0, a1, a2 = sos[0]

t = np.arange(0, 5, 1 / fs)
x = np.sin(2 * np.pi * 1.2 * t)

y = np.zeros_like(x)

s1 = 0.0
s2 = 0.0

for n in range(len(x)):
    y[n] = b0 * x[n] + s1

    new_s1 = b1 * x[n] - a1 * y[n] + s2
    new_s2 = b2 * x[n] - a2 * y[n]

    s1 = new_s1
    s2 = new_s2

# SciPy reference for the same single section
reference = sosfilt(sos[:1], x)

max_error = np.max(np.abs(y - reference))

print(f"Maximum absolute error: {max_error:.12e}")
