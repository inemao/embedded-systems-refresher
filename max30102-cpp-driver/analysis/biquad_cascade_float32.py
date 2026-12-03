
import numpy as np
from scipy.signal import butter, sosfilt

fs = 100.0

sos = butter(
    N=4,
    Wn=(0.3, 10.0),
    btype="bandpass",
    fs=fs,
    output="sos"
).astype(np.float32)

t = np.arange(0, 5, 1 / fs)
x = np.sin(2 * np.pi * 1.2 * t).astype(np.float32)

# Each biquad maintains two state variables
states = np.zeros((len(sos), 2), dtype=np.float32)
y = np.zeros_like(x)

for n, sample in enumerate(x):
    section_input = sample

    for i, section in enumerate(sos):
        b0, b1, b2, a0, a1, a2 = section

        s1, s2 = states[i]

        section_output = b0 * section_input + s1

        new_s1 = (
            b1 * section_input
            - a1 * section_output
            + s2
        )

        new_s2 = (
            b2 * section_input
            - a2 * section_output
        )

        states[i] = [new_s1, new_s2]
        section_input = section_output

    y[n] = section_input

reference = sosfilt(sos.astype(np.float64), x.astype(np.float64))

max_error = np.max(np.abs(y - reference))


# Compare numerical error with the reference signal amplitude
peak_amplitude = np.max(np.abs(reference))

relative_error = max_error / peak_amplitude

print(f"Reference peak amplitude: {peak_amplitude:.6f}")
print(f"Relative maximum error: {relative_error * 100:.6f}%")


print(f"Number of biquads: {len(sos)}")
print(f"Number of state variables: {states.size}")
print(f"Maximum absolute error: {max_error:.12e}")
