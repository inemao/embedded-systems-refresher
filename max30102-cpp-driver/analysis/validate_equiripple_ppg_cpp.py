
import numpy as np
import matplotlib.pyplot as plt

from scipy.signal import remez, lfilter

fs = 100.0
N = 381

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

# Match C++ coefficient quantization
h = h.astype(np.float32).astype(np.float64)

# Load C++ results
data = np.loadtxt(
    "analysis/equiripple_ppg_cpp.csv",
    delimiter=",",
    skiprows=1
)

n = data[:, 0].astype(int)
t = n / fs

# Recover original float32 representations
values = data[:, 1:].astype(np.float32).astype(np.float64)

raw = values[:, 0]
centered = values[:, 1]
raw_cpp = values[:, 2]
centered_cpp = values[:, 3]

# Double-precision reference outputs
raw_ref = lfilter(h, [1.0], raw)
centered_ref = lfilter(h, [1.0], centered)

# Arithmetic errors
raw_error = raw_cpp - raw_ref
centered_error = centered_cpp - centered_ref

# Exclude startup transient
steady = n >= N - 1

def report(name, error):
    max_error = np.max(np.abs(error))
    rmse = np.sqrt(np.mean(error**2))

    print(name)
    print(f"  Maximum error: {max_error:.12e}")
    print(f"  RMSE:          {rmse:.12e}")

    return max_error, rmse

print("FULL SIGNAL")
report("Raw FIR", raw_error)
report("Centered FIR", centered_error)

print("\nSTEADY STATE")

raw_max, raw_rmse = report(
    "Raw FIR", raw_error[steady]
)

centered_max, centered_rmse = report(
    "Centered FIR", centered_error[steady]
)

print("\nIMPROVEMENT FROM CENTERING")
print(f"Maximum error: {raw_max / centered_max:.2f}x")
print(f"RMSE:          {raw_rmse / centered_rmse:.2f}x")

# Calculate exact DC gain of quantized filter
dc_gain = np.sum(h)

print("\nDC RESPONSE")
print(f"DC gain: {dc_gain:.12e}")
print(f"DC attenuation: {20*np.log10(abs(dc_gain)):.6f} dB")
print(f"Residual DC: {100000 * dc_gain:.6f} counts")

# Normalize errors to cardiac amplitude
print("\nERROR RELATIVE TO CARDIAC AMPLITUDE")
print(f"Raw:      {100 * raw_max / 500:.9f}%")
print(f"Centered: {100 * centered_max / 500:.9f}%")

# Plot output signals
plt.figure(figsize=(10, 5))
plt.plot(t, raw_cpp, label="Raw FIR")
plt.plot(t, centered_cpp, label="Centered FIR")
plt.xlabel("Time (s)")
plt.ylabel("Amplitude (counts)")
plt.title("Raw vs. Centered FIR Output")
plt.legend()
plt.grid(True)
plt.tight_layout()

# Plot steady-state outputs
plt.figure(figsize=(10, 5))
plt.plot(t[steady], raw_cpp[steady], label="Raw FIR")
plt.plot(t[steady], centered_cpp[steady],
         label="Centered FIR")
plt.xlim(10, 15)
plt.xlabel("Time (s)")
plt.ylabel("Amplitude (counts)")
plt.title("Steady-State FIR Output")
plt.legend()
plt.grid(True)
plt.tight_layout()

# Plot arithmetic errors
plt.figure(figsize=(10, 4))
plt.plot(t, raw_error)
plt.xlabel("Time (s)")
plt.ylabel("Error (counts)")
plt.title("Raw FIR Arithmetic Error")
plt.grid(True)
plt.tight_layout()

plt.figure(figsize=(10, 4))
plt.plot(t, centered_error)
plt.xlabel("Time (s)")
plt.ylabel("Error (counts)")
plt.title("Centered FIR Arithmetic Error")
plt.grid(True)
plt.tight_layout()

plt.show()
