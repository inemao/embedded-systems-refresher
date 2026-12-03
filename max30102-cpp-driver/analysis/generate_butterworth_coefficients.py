
import numpy as np
from scipy.signal import butter

fs = 100.0
lowcut = 0.3
highcut = 10.0
order = 4

sos = butter(
    N=order,
    Wn=(lowcut, highcut),
    btype="bandpass",
    fs=fs,
    output="sos"
).astype(np.float32)

print("const std::array<Biquad, 4> sections = {{")

for section in sos:
    b0, b1, b2, a0, a1, a2 = section

    assert a0 == 1.0

    coefficients = [b0, b1, b2, a1, a2]

    values = ", ".join(
        f"{value:.9e}f" for value in coefficients
    )

    print(f"    Biquad({{{values}}}),")

print("}};")
