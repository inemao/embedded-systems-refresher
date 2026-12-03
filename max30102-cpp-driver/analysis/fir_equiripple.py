
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import remez, freqz

fs = 100.0
N = 401

bands = [
    0.0, 0.1,
    0.5, 10.0,
    12.0, 50.0
]

desired = [0, 1, 0]

weights = [10, 1, 1]

# Parks-McClellan optimization
h = remez(
    N,
    bands,
    desired,
    weight=weights,
    fs=fs
)

f, H = freqz(h, worN=65536, fs=fs)

magnitude = np.abs(H)

magnitude_db = 20 * np.log10(
    np.maximum(magnitude, 1e-12)
)

# Identify specified frequency bands
lower_stop = f <= 0.1

passband = (
    (f >= 0.5) & (f <= 10.0)
)

upper_stop = f >= 12.0

# Measure worst-case errors
lower_error = np.max(magnitude[lower_stop])

passband_error = np.max(
    np.abs(magnitude[passband] - 1)
)

upper_error = np.max(magnitude[upper_stop])

print("\nMaximum weighted band errors")

print(f"Lower stopband: "
      f"{weights[0] * lower_error:.9f}")

print(f"Passband: "
      f"{weights[1] * passband_error:.9f}")

print(f"Upper stopband: "
      f"{weights[2] * upper_error:.9f}")

print("\nError ratios")

print(f"Passband / lower stopband: "
      f"{passband_error / lower_error:.6f}")

print(f"Upper stopband / lower stopband: "
      f"{upper_error / lower_error:.6f}")

print(f"Number of taps: {N}")
print(f"Group delay: {(N - 1)/(2*fs):.3f} s")

print(f"Coefficient sum: {np.sum(h):.9f}")

print(f"Symmetry error: "
      f"{np.max(np.abs(h - h[::-1])):.9e}")

print("\nWorst-case band errors")

print(f"Lower stopband: {lower_error:.9f}")

print(f"Passband: {passband_error:.9f}")

print(f"Upper stopband: {upper_error:.9f}")

print(f"\nLower stopband maximum gain: "
      f"{20*np.log10(lower_error):.3f} dB")

print(f"Upper stopband maximum gain: "
      f"{20*np.log10(upper_error):.3f} dB")

print(f"Maximum passband gain error: "
      f"{100*passband_error:.4f}%")

fig, axes = plt.subplots(2, 1, figsize=(10, 8))

axes[0].plot(f, magnitude)
axes[0].set_ylabel("Magnitude")
axes[0].set_xlim(0, 15)

axes[1].plot(f, magnitude_db)
axes[1].set_ylabel("Magnitude (dB)")
axes[1].set_xlabel("Frequency (Hz)")
axes[1].set_xlim(0, 15)
axes[1].set_ylim(-100, 5)

for ax in axes:
    for edge in [0.1, 0.5, 10.0, 12.0]:
        ax.axvline(
            edge,
            linestyle="--",
            color="gray"
        )
    ax.grid(True)

plt.tight_layout()
plt.show()
