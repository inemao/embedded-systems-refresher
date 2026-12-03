
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import remez, freqz

fs = 100.0
N = 401

passband_edges = [0.5, 0.6, 0.7, 0.8, 1.0]

weights = [1, 1, 1]

plt.figure(figsize=(10, 6))

print(
    "Passband edge, "
    "Transition width, "
    "Lower stopband (dB), "
    "Passband error (%), "
    "Upper stopband (dB)"
)

for edge in passband_edges:

    bands = [
        0.0, 0.1,
        edge, 10.0,
        12.0, 50.0
    ]

    h = remez(
        N,
        bands,
        [0, 1, 0],
        weight=weights,
        fs=fs
    )

    # Include exact band edges in evaluation
    f_eval = np.unique(
        np.concatenate([
            np.linspace(0, fs / 2, 65537),
            bands
        ])
    )

    f, H = freqz(
        h,
        worN=f_eval,
        fs=fs
    )

    magnitude = np.abs(H)

    lower_stop = f <= 0.1
    passband = (f >= edge) & (f <= 10.0)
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

    print(
        f"{edge:.1f}, "
        f"{edge - 0.1:.1f}, "
        f"{20*np.log10(lower_error):.3f}, "
        f"{100*passband_error:.4f}, "
        f"{20*np.log10(upper_error):.3f}"
    )

    magnitude_db = 20 * np.log10(
        np.maximum(magnitude, 1e-12)
    )

    plt.plot(
        f,
        magnitude_db,
        label=f"Passband edge = {edge} Hz"
    )

plt.axhline(
    -40,
    linestyle="--",
    color="gray",
    label="Stopband requirement"
)

plt.axvline(0.1, linestyle="--", color="gray")

plt.xlim(0, 2)
plt.ylim(-100, 5)
plt.xlabel("Frequency (Hz)")
plt.ylabel("Magnitude (dB)")
plt.title("Equiripple Transition Width Sweep")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()
