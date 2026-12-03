import serial
import numpy as np
import matplotlib.pyplot as plt

from collections import deque
from matplotlib.animation import FuncAnimation

from scipy.signal import find_peaks

PORT = "/dev/cu.usbmodem11301"
BAUD = 115200

FS = 100
FIR_TAPS = 381
FIR_DELAY_SAMPLES = (FIR_TAPS - 1) // 2
FIR_DELAY_SECONDS = FIR_DELAY_SAMPLES / FS
WINDOW_SECONDS = 10
WINDOW_SAMPLES = FS * WINDOW_SECONDS

ser = serial.Serial(
    PORT,
    BAUD,
    timeout=0
)

ser.reset_input_buffer()

sample_numbers = deque(maxlen=WINDOW_SAMPLES)

red_raw = deque(maxlen=WINDOW_SAMPLES)
ir_raw = deque(maxlen=WINDOW_SAMPLES)

red_filtered = deque(maxlen=WINDOW_SAMPLES)
ir_filtered = deque(maxlen=WINDOW_SAMPLES)

receive_buffer = bytearray()

fig, axes = plt.subplots(
    4, 1,
    figsize=(12, 8),
    sharex=True
)

signals = [
    red_raw,
    ir_raw,
    red_filtered,
    ir_filtered
]

titles = [
    "Raw Red PPG",
    "Raw Infrared PPG",
    "Filtered Red PPG",
    "Filtered Infrared PPG (Inverted)"
]

lines = []

for ax, title in zip(axes, titles):
    line, = ax.plot([], [])

    ax.set_title(title)
    ax.set_ylabel("ADC counts")
    ax.grid(True)

    lines.append(line)

axes[-1].set_xlabel("Time (seconds)")

fig.tight_layout()

peak_markers, = axes[3].plot(
    [],
    [],
    "ro",
    markersize=5,
    label="Detected pulses"
)

axes[3].legend(loc="upper right")


def update(frame):

    receive_buffer.extend(
        ser.read(ser.in_waiting)
    )

    while b"\n" in receive_buffer:

        record, _, remaining = \
            receive_buffer.partition(b"\n")

        receive_buffer[:] = remaining

        try:
            fields = record.decode("ascii").strip().split(",")

            if len(fields) != 5:
                continue

            n = int(fields[0])
            red = int(fields[1])
            ir = int(fields[2])
            red_ac = float(fields[3])
            ir_ac = float(fields[4])

        except (ValueError, UnicodeDecodeError):
            continue

        sample_numbers.append(n)

        red_raw.append(red)
        ir_raw.append(ir)

        red_filtered.append(red_ac)
        ir_filtered.append(-ir_ac)

    if len(sample_numbers) < 2:
        return lines

    t = np.asarray(sample_numbers, dtype=float)

    t = (t - t[-1]) / FS

    for i, (ax, line, signal) in enumerate(
        zip(axes, lines, signals)
    ):
        if i < 2:
            line.set_data(t, signal)
        else:
            line.set_data(
                t - FIR_DELAY_SECONDS,
                signal
            )

        ax.set_xlim(-WINDOW_SECONDS, 0)

        ax.relim()
        ax.autoscale_view(
            scalex=False,
            scaley=True
        )

    ir_signal = np.asarray(
        ir_filtered,
        dtype=float
    )

    peaks, properties = find_peaks(
        ir_signal,
        distance=int(0.3 * FS),
        prominence=300.0
    )

    peak_markers.set_data(
        t[peaks] - FIR_DELAY_SECONDS,
        ir_signal[peaks]
    )

    if len(peaks) >= 2:

        peak_sample_numbers = np.asarray(
            sample_numbers,
            dtype=np.int64
        )[peaks]

        ibi_seconds = (
            np.diff(peak_sample_numbers) / FS
        )

        instantaneous_hr = 60.0 / ibi_seconds

        median_hr = np.median(instantaneous_hr)

        axes[3].set_title(
            f"Filtered Infrared PPG (Inverted) | "
            f"HR: {median_hr:.1f} BPM"
        )
    else:
        axes[3].set_title(
            "Filtered Infrared PPG (Inverted) | "
            "HR: -- BPM"
        )

    return lines


ani = FuncAnimation(
    fig,
    update,
    interval=50,
    cache_frame_data=False
)

try:
    plt.show()

finally:
    ser.close()