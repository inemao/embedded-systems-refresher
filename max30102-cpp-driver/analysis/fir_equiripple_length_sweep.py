
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import remez, freqz

fs = 100.0

lengths = list(range(351, 402, 10))

bands = [
    0.0, 0.1,
    0.7, 10.0,
    12.0, 50.0
]

weights = [1, 1, 1]

f_eval = np.unique(
    np.concatenate([
        np.linspace(0, fs / 2, 65537),
        bands
    ])
)

plt.figure(figsize=(10, 6))

print(
    "Taps, "
    "Delay (s), "
    "Lower stopband (dB), "
    "Passband error (%), "
    "Upper stopband (dB), "
    "Multiplications, "
    "Result"
)

for N in lengths:

    h = remez(
        N,
        bands,
        [0, 1, 0],
        weight=weights,
        fs=fs
    )

    h = h.astype(np.float32).astype(np.float64)

    f, H = freqz(
        h,
        worN=f_eval,
        fs=fs
    )

    magnitude = np.abs(H)

    lower_stop = f <= 0.1

    passband = (
        (f >= 0.7) & (f <= 10.0)
    )

    upper_stop = f >= 12.0

    lower_error = np.max(
        magnitude[lower_stop]
    )

    passband_error = np.max(
        np.abs(magnitude[passband] - 1)
    )

    upper_error = np.max(
        magnitude[upper_stop]
    )

    delay = (N - 1) / (2 * fs)

    multiplications = (N + 1) // 2

    passed = (
        lower_error <= 0.01
        and passband_error <= 0.01
        and upper_error <= 0.01
        and delay <= 2.0
    )

    result = "PASS" if passed else "FAIL"

    print(
        f"{N}, "
        f"{delay:.3f}, "
        f"{20*np.log10(lower_error):.3f}, "
        f"{100*passband_error:.4f}, "
        f"{20*np.log10(upper_error):.3f}, "
        f"{multiplications}, "
        f"{result}"
    )

    magnitude_db = 20 * np.log10(
        np.maximum(magnitude, 1e-12)
    )

    plt.plot(
        f,
        magnitude_db,
        label=f"N={N}"
    )

plt.axhline(
    -40,
    linestyle="--",
    color="gray",
    label="Stopband requirement"
)

plt.xlim(0, 2)
plt.ylim(-100, 5)
plt.xlabel("Frequency (Hz)")
plt.ylabel("Magnitude (dB)")
plt.title("Equiripple Filter Length Sweep")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()
