
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import freqz

fs = 100.0
f_low = 0.3
f_high = 10.0

N = 201
M = (N - 1) // 2

n = np.arange(-M, M + 1)

# Ideal bandpass impulse response
h_ideal = (
    (2 * f_high / fs)
    * np.sinc(2 * f_high * n / fs)
    - (2 * f_low / fs)
    * np.sinc(2 * f_low * n / fs)
)

# Apply different windows
h_rect = h_ideal.copy()
h_hamming = h_ideal * np.hamming(N)

filters = {
    "Rectangular": h_rect,
    "Hamming": h_hamming
}

test_frequencies = [
    0.0, 0.1, 0.3, 0.5,
    1.2, 2.4, 3.6, 4.8, 6.0,
    10.0, 12.0, 15.0
]

fig, axes = plt.subplots(2, 1, figsize=(10, 8))

for name, h in filters.items():

    f, H = freqz(h, worN=16384, fs=fs)

    magnitude = np.abs(H)

    magnitude_db = 20 * np.log10(
        np.maximum(magnitude, 1e-12)
    )

    axes[0].plot(f, magnitude, label=name)
    axes[1].plot(f, magnitude_db, label=name)

    _, H_test = freqz(
        h,
        worN=test_frequencies,
        fs=fs
    )

    print(f"\n{name} window")
    print(f"Coefficient sum: {np.sum(h):.9f}")
    print("Frequency, Gain, Gain (dB)")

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

axes[0].set_title("FIR Window Comparison")
axes[0].set_ylabel("Magnitude")

axes[1].set_xlabel("Frequency (Hz)")
axes[1].set_ylabel("Magnitude (dB)")
axes[1].set_ylim(-100, 5)

for ax in axes:
    ax.set_xlim(0, 15)
    ax.axvline(0.3, linestyle="--", color="gray")
    ax.axvline(10.0, linestyle="--", color="gray")
    ax.legend()
    ax.grid(True)

plt.tight_layout()
plt.show()
