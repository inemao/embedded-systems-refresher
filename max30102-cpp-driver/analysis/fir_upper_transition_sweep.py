
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import remez, freqz

fs = 100.0
N = 381

stopband_edges = [
    10.5,
    10.75,
    11.0,
    11.5,
    12.0
]

plt.figure(figsize=(10, 6))

print(
    "Stopband edge, "
    "Transition width, "
    "Lower stopband (dB), "
    "Passband error (%), "
    "Upper stopband (dB), "
    "Peak transition gain, "
    "Global peak gain"
)

for edge in stopband_edges:

    bands = [
        0.0, 0.1,
        0.7, 10.0,
        edge, 50.0
    ]

    try:
        h = remez(
            N,
            bands,
            [0, 1, 0],
            weight=[1, 1, 1],
            fs=fs
        )
    except ValueError as error:
        print(f"{edge}: {error}")
        continue

    h = h.astype(np.float32).astype(np.float64)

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

    gain = np.abs(H)

    lower_stop = f <= 0.1

    passband = (
        (f >= 0.7) & (f <= 10.0)
    )

    upper_stop = f >= edge

    transition = (
        (f >= 10.0) & (f <= edge)
    )

    lower_error = np.max(gain[lower_stop])

    passband_error = np.max(
        np.abs(gain[passband] - 1)
    )

    upper_error = np.max(gain[upper_stop])

    peak_transition = np.max(
        gain[transition]
    )

    global_peak = np.max(gain)

    print(
        f"{edge:.2f}, "
        f"{edge - 10.0:.2f}, "
        f"{20*np.log10(lower_error):.3f}, "
        f"{100*passband_error:.4f}, "
        f"{20*np.log10(upper_error):.3f}, "
        f"{peak_transition:.6f}, "
        f"{global_peak:.6f}"
    )

    plt.plot(
        f,
        20 * np.log10(
            np.maximum(gain, 1e-12)
        ),
        label=f"Stopband edge = {edge} Hz"
    )

plt.axhline(
    20 * np.log10(1.01),
    linestyle="--",
    color="red",
    label="Maximum permissible gain"
)

plt.axhline(
    -40,
    linestyle="--",
    color="gray",
    label="Stopband requirement"
)

plt.xlim(9, 13)
plt.ylim(-80, 50)
plt.xlabel("Frequency (Hz)")
plt.ylabel("Magnitude (dB)")
plt.title("Upper Transition Band Sweep")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()
