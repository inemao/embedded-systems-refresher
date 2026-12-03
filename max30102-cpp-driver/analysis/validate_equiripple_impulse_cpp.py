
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

# Generate the reference coefficients
h = remez(
    N,
    bands,
    [0, 1, 0],
    weight=[1, 1, 1],
    fs=fs
)

# Match the coefficient precision used in C++
h = h.astype(np.float32).astype(np.float64)

# Load C++ output
data = np.loadtxt(
    "analysis/equiripple_impulse_cpp.csv",
    delimiter=",",
    skiprows=1
)

n = data[:, 0].astype(int)

# Recover the original float32 values
x = data[:, 1].astype(np.float32).astype(np.float64)

y_cpp = data[:, 2].astype(np.float32).astype(np.float64)

# Double-precision reference
y_ref = lfilter(h, [1.0], x)

# Calculate numerical error
error = y_cpp - y_ref

max_error = np.max(np.abs(error))
rmse = np.sqrt(np.mean(error**2))
peak = np.max(np.abs(y_ref))

relative_error = 100 * max_error / peak

print(f"Samples: {len(x)}")
print(f"Maximum absolute error: {max_error:.12e}")
print(f"RMSE: {rmse:.12e}")
print(f"Reference peak: {peak:.12e}")
print(f"Relative maximum error: {relative_error:.9f}%")

# Additional structural checks
symmetry_error = np.max(
    np.abs(y_cpp[:N] - y_cpp[:N][::-1])
)

tail_error = np.max(np.abs(y_cpp[N:]))

print(f"Symmetry error: {symmetry_error:.12e}")
print(f"Maximum tail amplitude: {tail_error:.12e}")

passed = (
    np.all(np.isfinite(y_cpp))
    and max_error == 0.0
    and symmetry_error == 0.0
    and tail_error == 0.0
)

print("PASS" if passed else "FAIL")

# Plot the impulse response
plt.figure(figsize=(10, 5))

plt.plot(
    n / fs, y_ref,
    label="SciPy reference"
)

plt.plot(
    n / fs, y_cpp,
    "--", label="C++ implementation"
)

plt.xlim(0, 4.5)
plt.xlabel("Time (s)")
plt.ylabel("Amplitude")
plt.title("Equiripple FIR Impulse Response")
plt.legend()
plt.grid(True)
plt.tight_layout()

# Plot numerical error
plt.figure(figsize=(10, 4))

plt.plot(n / fs, error)
plt.xlabel("Time (s)")
plt.ylabel("Absolute signed error")
plt.title("C++ Minus SciPy Reference")
plt.grid(True)
plt.tight_layout()

plt.show()
