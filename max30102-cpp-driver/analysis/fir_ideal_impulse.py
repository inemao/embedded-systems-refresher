
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import freqz

fs = 100.0

f_low = 0.3
f_high = 10.0

N = 201
M = (N - 1) // 2

n = np.arange(-M, M + 1)

# Normalized angular frequencies
omega_low = 2 * np.pi * f_low / fs
omega_high = 2 * np.pi * f_high / fs

h = np.zeros(N)

nonzero = n != 0

h[nonzero] = (
    np.sin(omega_high * n[nonzero])
    - np.sin(omega_low * n[nonzero])
) / (np.pi * n[nonzero])

# Evaluate the limit at n = 0
h[M] = (omega_high - omega_low) / np.pi

print(f"Number of coefficients: {len(h)}")
print(f"Center coefficient: {h[M]:.9f}")
print(f"Sum of coefficients: {np.sum(h):.9f}")

symmetry_error = np.max(np.abs(h - h[::-1]))

print(f"Symmetry error: {symmetry_error:.9e}")

plt.figure(figsize=(10, 5))
plt.stem(n, h)
plt.xlabel("Sample index")
plt.ylabel("Amplitude")
plt.title("Truncated Ideal Bandpass Impulse Response")
plt.grid(True)
plt.tight_layout()
plt.show()


# Evaluate the truncated FIR frequency response
f, H = freqz(h, worN=16384, fs=fs)

magnitude = np.abs(H)

magnitude_db = 20 * np.log10(
    np.maximum(magnitude, 1e-12)
)

# Evaluate clinically relevant frequencies
test_frequencies = [
    0.0, 0.1, 0.3, 0.5,
    1.2, 2.4, 3.6, 4.8, 6.0,
    10.0, 12.0, 15.0
]

_, H_test = freqz(
    h,
    worN=test_frequencies,
    fs=fs
)

print("\nFrequency, Gain, Gain (dB)")

for frequency, response in zip(
    test_frequencies, H_test
):
    gain = np.abs(response)
    db = 20 * np.log10(max(gain, 1e-12))

    print(
        f"{frequency:.1f}, "
        f"{gain:.6f}, "
        f"{db:.3f}"
    )

fig, axes = plt.subplots(2, 1, figsize=(10, 8))

axes[0].plot(f, magnitude)
axes[0].set_ylabel("Magnitude")
axes[0].set_title("Rectangular-Window FIR")
axes[0].set_xlim(0, 15)

axes[1].plot(f, magnitude_db)
axes[1].set_xlabel("Frequency (Hz)")
axes[1].set_ylabel("Magnitude (dB)")
axes[1].set_xlim(0, 15)
axes[1].set_ylim(-100, 5)

for ax in axes:
    ax.axvline(0.3, linestyle="--", color="gray")
    ax.axvline(10.0, linestyle="--", color="gray")
    ax.grid(True)

plt.tight_layout()
plt.show()
