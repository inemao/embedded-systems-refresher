
import numpy as np
from scipy.signal import remez, lfilter

fs = 100.0
N = 401
M = (N - 1) // 2

# Generate quantized FIR coefficients
h = remez(
    N,
    [0.0, 0.1, 0.7, 10.0, 12.0, 50.0],
    [0, 1, 0],
    weight=[1, 1, 1],
    fs=fs
).astype(np.float32)

# Generate synthetic PPG
t = np.arange(2000) / fs

raw = (
    100000.0
    + 500.0 * np.sin(2 * np.pi * 1.2 * t)
).astype(np.float32)

centered = raw - np.float32(100000.0)


def conventional_fir(x, h):

    output = np.zeros(len(x), dtype=np.float32)

    padded = np.pad(x, (N - 1, 0))

    for n in range(len(x)):

        acc = np.float32(0.0)

        for k in range(N):

            acc += h[k] * padded[n + N - 1 - k]

        output[n] = acc

    return output

def conventional_fir_double_acc(x, h):

    output = np.zeros(len(x), dtype=np.float64)

    padded = np.pad(x, (N - 1, 0))

    for n in range(len(x)):

        acc = np.float64(0.0)

        for k in range(N):

            product = np.float32(
                h[k] * padded[n + N - 1 - k]
            )

            acc += np.float64(product)

        output[n] = acc

    return output

def symmetric_fir(x, h):

    output = np.zeros(len(x), dtype=np.float32)

    padded = np.pad(x, (N - 1, 0))

    for n in range(len(x)):

        acc = np.float32(0.0)

        for k in range(M):

            pair = (
                padded[n + N - 1 - k]
                + padded[n + k]
            )

            acc += h[k] * pair

        # Unpaired center coefficient
        acc += h[M] * padded[n + M]

        output[n] = acc

    return output


def evaluate(name, output, reference):

    # Exclude the initial FIR startup transient
    error = (
        output[N - 1:].astype(np.float64)
        - reference[N - 1:]
    )

    max_error = np.max(np.abs(error))
    rmse = np.sqrt(np.mean(error**2))

    print(
        f"{name:25s} "
        f"Max error: {max_error:.12e} "
        f"RMSE: {rmse:.12e}"
    )


# Double-precision references
h_ref = h.astype(np.float64)

raw_ref = lfilter(
    h_ref, [1.0], raw.astype(np.float64)
)

centered_ref = lfilter(
    h_ref, [1.0], centered.astype(np.float64)
)

# Compare the four implementations
evaluate(
    "Conventional raw",
    conventional_fir(raw, h),
    raw_ref
)

evaluate(
    "Symmetric raw",
    symmetric_fir(raw, h),
    raw_ref
)

evaluate(
    "Conventional centered",
    conventional_fir(centered, h),
    centered_ref
)

evaluate(
    "Symmetric centered",
    symmetric_fir(centered, h),
    centered_ref
)

evaluate(
    "Double accumulator raw",
    conventional_fir_double_acc(raw, h),
    raw_ref
)

evaluate(
    "Double accumulator centered",
    conventional_fir_double_acc(centered, h),
    centered_ref
)