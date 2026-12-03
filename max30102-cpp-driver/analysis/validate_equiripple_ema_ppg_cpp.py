
import numpy as np
import matplotlib.pyplot as plt

from scipy.signal import remez, lfilter

fs = 100.0
N = 381

# Match the C++ alpha representation
alpha = float(np.float32(0.001))

bands = [
    0.0, 0.1,
    0.7, 10.0,
    10.75, 50.0
]

h = remez(
    N,
    bands,
    [0, 1, 0],
    weight=[1, 1, 1],
    fs=fs
)

h = h.astype(np.float32).astype(np.float64)

# Load C++ results
data = np.loadtxt(
    "analysis/equiripple_ema_ppg_cpp.csv",
    delimiter=",",
    skiprows=1
)

assert data.shape == (6000, 5)
assert np.all(np.isfinite(data))

n = data[:, 0].astype(int)
t = n / fs

assert np.array_equal(n, np.arange(6000))

values = data[:, 1:].astype(np.float32).astype(np.float64)

raw = values[:, 0]
dc_cpp = values[:, 1]
centered_cpp = values[:, 2]
y_cpp = values[:, 3]

# Double-precision EMA reference
dc_ref = np.empty_like(raw)
dc_ref[0] = raw[0]

for i in range(1, len(raw)):
    dc_ref[i] = (
        dc_ref[i - 1]
        + alpha * (raw[i] - dc_ref[i - 1])
    )

centered_ref = raw - dc_ref

# Reference FIR using C++ centered input
y_fir_ref = lfilter(h, [1.0], centered_cpp)

# Full double-precision pipeline
y_full_ref = lfilter(h, [1.0], centered_ref)

# Isolate numerical errors
errors = {
    "Reconstructed EMA baseline":
        dc_cpp - dc_ref,

    "Centered signal":
        centered_cpp - centered_ref,

    "FIR arithmetic":
        y_cpp - y_fir_ref,

    "Propagated EMA arithmetic":
        y_fir_ref - y_full_ref,

    "Total pipeline":
        y_cpp - y_full_ref
}

print(f"Samples: {len(raw)}")

for name, error in errors.items():
    max_error = np.max(np.abs(error))
    rmse = np.sqrt(np.mean(error**2))

    print(f"\n{name}")
    print(f"  Maximum error: {max_error:.12e}")
    print(f"  RMSE:          {rmse:.12e}")

# Normalize total error to cardiac amplitude
total_max = np.max(
    np.abs(errors["Total pipeline"])
)

print(
    f"\nRelative maximum pipeline error: "
    f"{100 * total_max / 500:.9f}%"
)

# Plot baseline estimate
plt.figure(figsize=(10, 5))
plt.plot(t, raw, label="Raw PPG")
plt.plot(t, dc_cpp, label="EMA baseline")
plt.xlabel("Time (s)")
plt.ylabel("Amplitude (counts)")
plt.legend()
plt.grid(True)
plt.tight_layout()

# Plot filtered output
plt.figure(figsize=(10, 5))
plt.plot(t, y_full_ref, label="Reference")
plt.plot(t, y_cpp, "--", label="C++")
plt.xlabel("Time (s)")
plt.ylabel("Amplitude (counts)")
plt.title("Combined EMA-FIR Output")
plt.legend()
plt.grid(True)
plt.tight_layout()

# Compare sources of arithmetic error
plt.figure(figsize=(10, 5))

for name in [
    "FIR arithmetic",
    "Propagated EMA arithmetic",
    "Total pipeline"
]:
    plt.plot(t, errors[name], label=name)

plt.xlabel("Time (s)")
plt.ylabel("Error (counts)")
plt.title("Pipeline Arithmetic Error")
plt.legend()
plt.grid(True)
plt.tight_layout()

plt.show()
