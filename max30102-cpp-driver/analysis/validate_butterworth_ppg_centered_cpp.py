
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import butter, sosfilt

fs = 100.0

# Load the C++ impulse response
csv_path = (
    Path(__file__).parent /
    "butterworth_ppg_centered_cpp.csv"
)

data = np.loadtxt(
    csv_path,
    delimiter=",",
    skiprows=1
)

n = data[:, 0]
x = data[:, 1]
y_cpp = data[:, 2]

t = n / fs

# Reproduce the quantized C++ coefficients
sos = butter(
    N=4,
    Wn=(0.3, 10.0),
    btype="bandpass",
    fs=fs,
    output="sos"
).astype(np.float32)

# Double-precision reference using quantized coefficients
y_ref = sosfilt(sos.astype(np.float64), x)

# Calculate numerical errors
error = y_cpp - y_ref

max_error = np.max(np.abs(error))
rmse = np.sqrt(np.mean(error**2))
peak = np.max(np.abs(y_ref))

relative_error = 100.0 * max_error / peak

print(f"Number of samples: {len(x)}")
print(f"Maximum absolute error: {max_error:.12e}")
print(f"RMSE: {rmse:.12e}")
print(f"Reference peak: {peak:.9f}")
print(f"Relative maximum error: {relative_error:.6f}%")

# Evaluate the final 5 seconds separately
steady_state = t >= 15.0

steady_error = error[steady_state]
steady_ref = y_ref[steady_state]

steady_max_error = np.max(np.abs(steady_error))
steady_rmse = np.sqrt(np.mean(steady_error**2))
steady_peak = np.max(np.abs(steady_ref))

steady_relative_error = (
    100.0 * steady_max_error / steady_peak
)

print("\nSteady-state analysis:")
print(f"Maximum error: {steady_max_error:.9e}")
print(f"RMSE: {steady_rmse:.9e}")
print(f"Reference peak: {steady_peak:.6f}")
print(f"Relative maximum error: {steady_relative_error:.6f}%")

# Plot impulse responses and numerical error

fig, axes = plt.subplots(3, 1, figsize=(10, 9))

axes[0].plot(t, y_ref, label="SciPy reference")
axes[0].plot(t, y_cpp, "--", label="C++ cascade")
axes[0].set_title("Startup Transient")
axes[0].set_xlim(0, 10)
axes[0].legend()

axes[1].plot(t[steady_state], steady_ref,
             label="SciPy reference")
axes[1].plot(t[steady_state], y_cpp[steady_state],
             "--", label="C++ cascade")
axes[1].set_title("Steady-State Cardiac Signal")
axes[1].legend()

axes[2].plot(t, error)
axes[2].set_title("Numerical Error")
axes[2].set_ylabel("Error (counts)")
axes[2].set_xlabel("Time (s)")

for ax in axes:
    ax.grid(True)

plt.tight_layout()
plt.show()
