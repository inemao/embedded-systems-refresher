
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import butter, sosfilt

fs = 100.0
alpha = float(np.float32(0.001))

# Load C++ data
csv_path = (
    Path(__file__).parent /
    "adaptive_ema_butterworth_cpp.csv"
)

data = np.loadtxt(csv_path, delimiter=",", skiprows=1)

t = data[:, 0] / fs
x = data[:, 1]
dc_cpp = data[:, 2]
centered_cpp = data[:, 3]
y_cpp = data[:, 4]

# Double-precision EMA reference
dc_ref = np.zeros_like(x)
dc_ref[0] = x[0]

for n in range(1, len(x)):
    dc_ref[n] = (
        dc_ref[n - 1]
        + alpha * (x[n] - dc_ref[n - 1])
    )

centered_ref = x - dc_ref

# Reproduce quantized Butterworth coefficients
sos = butter(
    N=4,
    Wn=(0.3, 10.0),
    btype="bandpass",
    fs=fs,
    output="sos"
).astype(np.float32).astype(np.float64)

# Reference using C++ centered input
y_bw_ref = sosfilt(sos, centered_cpp)

# Reference for the complete pipeline
y_full_ref = sosfilt(sos, centered_ref)

# Error decomposition
ema_error = dc_cpp - dc_ref
bw_error = y_cpp - y_bw_ref
preprocessing_error = y_bw_ref - y_full_ref
total_error = y_cpp - y_full_ref

errors = {
    "EMA baseline": ema_error,
    "Butterworth arithmetic": bw_error,
    "Propagated preprocessing": preprocessing_error,
    "Total pipeline": total_error,
    "Centered signal": centered_cpp - centered_ref,
}

for name, error in errors.items():
    print(f"\n{name}:")
    print(f"Maximum error: {np.max(np.abs(error)):.9e}")
    print(f"RMSE: {np.sqrt(np.mean(error**2)):.9e}")

# Plot baseline and errors
fig, axes = plt.subplots(3, 1, figsize=(10, 9))

axes[0].plot(t, dc_ref - 100000, label="Python")
axes[0].plot(t, dc_cpp - 100000, "--", label="C++")
axes[0].set_title("EMA Baseline Variation")
axes[0].set_ylabel("Counts above 100,000")
axes[0].legend()

axes[1].plot(t, ema_error)
axes[1].set_title("EMA Numerical Error")

axes[2].plot(t, bw_error, label="Butterworth")
axes[2].plot(t, preprocessing_error, label="Preprocessing")
axes[2].plot(t, total_error, label="Total")
axes[2].set_title("Output Error Decomposition")
axes[2].set_xlabel("Time (s)")
axes[2].legend()

for ax in axes:
    ax.grid(True)

plt.tight_layout()
plt.show()
