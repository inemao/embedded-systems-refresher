
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import freqz

fs = 100.0
f_low = 0.3
f_high = 10.0

lengths = [201, 401, 801, 1601]

test_frequencies = [
    0.0, 0.1, 0.3, 0.5,
    1.2, 2.4, 3.6, 4.8, 6.0
]

plt.figure(figsize=(10, 5))

for N in lengths:

    M = (N - 1) // 2
    n = np.arange(-M, M + 1)

    h_ideal = (
        (2 * f_high / fs)
        * np.sinc(2 * f_high * n / fs)
        - (2 * f_low / fs)
        * np.sinc(2 * f_low * n / fs)
    )

    h = h_ideal * np.hamming(N)

    f, H = freqz(h, worN=16384, fs=fs)

    magnitude_db = 20 * np.log10(
        np.maximum(np.abs(H), 1e-12)
    )

    plt.plot(f, magnitude_db, label=f"N={N}")

    _, H_test = freqz(
        h,
        worN=test_frequencies,
        fs=fs
    )

    cardiac_gain = np.abs(H_test[4:])

    max_gain_error = (
        100 * np.max(np.abs(cardiac_gain - 1))
    )

    print(f"\nNumber of taps: {N}")
    print(f"Group delay: {M / fs:.3f} s")
    print(f"DC gain: {abs(H_test[0]):.9f}")
    print(f"Maximum cardiac gain error: "
          f"{max_gain_error:.4f}%")

    print("Frequency, Gain (dB)")

    for frequency, response in zip(
        test_frequencies, H_test
    ):
        db = 20 * np.log10(
            max(abs(response), 1e-12)
        )

        print(f"{frequency:.1f}, {db:.3f}")

plt.xlim(0, 2)
plt.ylim(-100, 5)
plt.axvline(0.3, linestyle="--", color="gray")
plt.xlabel("Frequency (Hz)")
plt.ylabel("Magnitude (dB)")
plt.title("Hamming FIR Length Comparison")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()
