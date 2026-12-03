
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import butter, sosfreqz

fs = 100.0

filters = {
    "Filter A (0.5–3 Hz)": (0.5, 3.0),
    "Filter B (0.3–10 Hz)": (0.3, 10.0),
}

plt.figure(figsize=(10, 6))

for name, cutoff in filters.items():
    sos = butter(
        N=4,
        Wn=cutoff,
        btype="bandpass",
        fs=fs,
        output="sos"
    )


    print(f"\n{name}")
    print(f"Number of second-order sections: {sos.shape[0]}")
    print("Columns: b0, b1, b2, a0, a1, a2")
    print(sos)


    print("\nPoles of each biquad:")

    for i, section in enumerate(sos):
        a0, a1, a2 = section[3:]
        poles = np.roots([a0, a1, a2])

        print(
            f"Section {i + 1}: "
            f"poles={poles}, "
            f"magnitudes={np.abs(poles)}"
        )


    # Find the pole closest to the unit circle
    all_poles = []

    for section in sos:
        poles = np.roots(section[3:])
        all_poles.extend(poles)

    max_radius = np.max(np.abs(all_poles))

    print(f"\nLargest pole magnitude: {max_radius:.6f}")
    print(f"Distance from unit circle: {1 - max_radius:.6f}")


    # Simulate 32-bit coefficient storage
    sos_float32 = sos.astype(np.float32)

    original_poles = []
    quantized_poles = []

    for original, quantized in zip(sos, sos_float32):
        original_poles.extend(np.roots(original[3:]))
        quantized_poles.extend(np.roots(quantized[3:]))

    original_radius = np.max(np.abs(original_poles))
    quantized_radius = np.max(np.abs(quantized_poles))

    print(f"Float64 maximum pole radius: {original_radius:.9f}")
    print(f"Float32 maximum pole radius: {quantized_radius:.9f}")
    print(f"Change in maximum radius: {quantized_radius - original_radius:.9e}")




    f, H = sosfreqz(sos, worN=4096, fs=fs)

    magnitude_db = 20 * np.log10(
        np.maximum(np.abs(H), 1e-12)
    )

    plt.plot(f, magnitude_db, label=name)

plt.xlabel("Frequency (Hz)")
plt.ylabel("Magnitude (dB)")
plt.title("Butterworth Band-Pass Frequency Response")
plt.xlim(0, 15)
plt.ylim(-80, 5)
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.show()
