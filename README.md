# Embedded Systems Refresher

A structured C/C++ and embedded-systems refresher focused on rebuilding practical firmware-development skills through progressively more advanced projects.

The repository progresses from hardware-independent C simulations to real-time firmware running on a Raspberry Pi Pico 2, with an eventual emphasis on biomedical-device development.

## Goals

* Refresh C programming fundamentals
* Develop embedded-C programming skills
* Refresh modern C++
* Practice microcontroller architecture and peripheral programming
* Develop firmware using simulated and physical hardware
* Practice real-time and concurrent programming concepts
* Develop experience with sensor acquisition and host-device communication
* Apply embedded-system principles to biomedical devices

## Projects

### Week 1 — C Foundations

A simulated physiological signal analyzer using 12-bit ADC samples.

Topics:

* Fixed-width integer types
* Arrays and pointers
* Pointer arithmetic
* Structs and memory alignment
* Integer overflow
* `const`
* Header/source separation
* Defensive input checking
* Compiler warnings
* Basic signal processing

See [`week01-c-foundations`](week01-c-foundations/).

### Week 2 — Firmware Integration

A simulated embedded acquisition system integrating several firmware components into a producer-consumer architecture.

Topics:

* `static`, `const`, and `volatile`
* Bit manipulation and register concepts
* Finite-state machines
* Simulated ADC acquisition
* Polling versus interrupts
* Circular buffers
* Single-producer/single-consumer ring buffers
* C11 atomics
* Acquire/release memory ordering
* Event flags and counters
* Overflow detection
* Buffer sizing
* High-water marks and hysteresis
* Producer-consumer timing

Experiments explored temporary processing stalls, sustained producer-consumer throughput mismatches, buffer overflow, and event-loss behavior.

See [`week02-firmware-integration`](week02-firmware-integration/).

### Week 3 — Raspberry Pi Pico 2 Hardware

Firmware concepts were transferred from simulation to a Raspberry Pi Pico 2.

Projects include:

#### GPIO and Interrupts

* Onboard LED control
* Push-button input with an internal pull-up
* Active-low GPIO logic
* Edge detection
* Mechanical-switch debouncing
* Non-blocking debounce
* GPIO interrupt callbacks
* Deferred processing outside interrupt context

#### Repeating Timers

Implemented periodic timer callbacks and explored:

* Periodic execution
* Fixed-rate 1 kHz events
* Interrupt/callback execution constraints
* Atomic event counting
* Separating time-critical callbacks from slower main-loop processing

#### ADC Acquisition

Connected a potentiometer to GPIO26 / ADC0 and acquired 12-bit ADC measurements across the 0–4095 digital range.

#### Real-Time ADC Ring Buffer

Implemented a 1 kHz producer-consumer acquisition pipeline:

```text
Repeating timer
      |
      v
  ADC read
      |
      v
SPSC ring buffer
      |
      v
  Main loop
      |
      v
Processing / diagnostics
```

The repeating-timer callback acts as the producer, while the main loop acts as the consumer.

Experiments demonstrated:

* Stable acquisition at approximately 1,000 samples per second
* Zero overflow when the consumer keeps pace with acquisition
* Buffer overflow when the consumer was intentionally limited to approximately 500 samples per second
* High-water monitoring before data loss occurs
* A temporary 14 ms consumer pause producing a 14-sample backlog while remaining within the 15-sample usable ring-buffer capacity
* The distinction between buffering temporary latency and attempting to compensate for a sustained throughput deficit

### Pico 2 ADC → USB → Python Streaming

Built an end-to-end real-time data acquisition pipeline:

- Samples the RP2350 ADC at 1 kHz using a repeating timer
- Transfers samples from the timer callback through an atomic SPSC ring buffer
- Assigns sequence numbers for end-to-end sample-loss detection
- Reports firmware ring-buffer overflows separately
- Streams structured records over USB CDC
- Parses the stream in Python using PySerial
- Maintains a rolling 2-second sample window
- Visualizes the ADC waveform live with Matplotlib at ~20 FPS

Serial protocol:

- `S,<sequence>,<adc_value>` — ADC sample
- `O,<overflow_count>` — firmware overflow diagnostic

Validation with a potentiometer produced approximately 1,000 samples/s with zero detected sequence losses and zero Pico ring-buffer overflows.

See [`week03-pico2-hardware`](week03-pico2-hardware/).

### MAX30102 — Interrupt-Driven Acquisition with FreeRTOS

Implemented an interrupt-driven biomedical sensor acquisition pipeline using the Raspberry Pi Pico 2 (RP2350), MAX30102 optical sensor, and FreeRTOS V11.3.3.

The project demonstrates register-level peripheral communication, interrupt-to-task synchronization, priority-based scheduling, and intertask communication.

#### System Architecture

```text
MAX30102 optical sensor
    |  Red / IR measurements at 100 Hz
    |  Data-ready interrupt
    v
RP2350 GPIO interrupt handler
    |  Direct-to-task notification
    v
FreeRTOS acquisition task (priority 2)
    |  Read MAX30102 FIFO over I2C
    |  Send samples using xQueueSend()
    v
FreeRTOS queue (32 samples)
    |  xQueueReceive()
    v
FreeRTOS processing task (priority 1)
    |  Independent Red / IR processing
    v
Adaptive offset EMA
    |  Baseline estimation and AC extraction
    v
381-tap symmetric equiripple FIR
    |  Filtered PPG waveforms
    v
USB CDC serial stream
    |
    v
Python host application
    |  Live waveform visualization
    |  FIR delay compensation
    |  Systolic peak detection
    v
Prototype pulse rate estimation
```

A separate heartbeat task runs at priority 1.
Periodic heartbeat logging is disabled during
continuous CSV waveform streaming.

#### Implementation

- Register-level I2C communication with the MAX30102.
- Red and infrared optical measurements configured at 100 samples per second.
- GPIO interrupt handler using FreeRTOS direct-to-task notifications.
- Acquisition task that reads available samples from the sensor FIFO.
- Producer–consumer communication through a 32-element FreeRTOS queue.
- Nonblocking queue sends with overflow counting.
- Blocking queue receives to avoid unnecessary polling.
- Priority-based scheduling with acquisition at priority 2 and processing at priority 1.

#### Engineering Design Decisions

**Interrupt-driven acquisition:** The acquisition task blocks while waiting for sensor events, avoiding continuous polling when no new data is available.

**Task priorities:** Acquisition has higher priority than processing to reduce the risk of sensor FIFO overflow. The processing task consumes buffered samples when scheduled.

**Queue-based communication:** A FreeRTOS queue separates sensor acquisition from downstream processing. This allows signal-processing algorithms to evolve without tightly coupling them to the sensor driver.

**Nonblocking queue sends:** Acquisition does not wait for the processing task when the queue is full. Instead, the implementation counts unsuccessful queue sends.

#### Preliminary Validation

Initial hardware testing demonstrated:

- Sensor acquisition and processing operating at the configured 100 Hz sample rate.
- Processing sample counts keeping pace with acquisition counts during observed test intervals.
- A maximum observed producer-side queue depth of one sample under the tested workload.
- Continued heartbeat output during acquisition and processing.
- Task notification blocking intervals of approximately 6–7 RTOS ticks during diagnostic testing.

These observations establish basic functional operation under the tested conditions. They do not yet establish worst-case scheduling latency, long-duration reliability, or guaranteed lossless acquisition.

This is an educational engineering prototype, not a clinically validated pulse oximeter.

### MAX30102 — Real-Time Embedded PPG Signal Processing

Extended the FreeRTOS acquisition architecture with a dual-channel digital signal processing pipeline running on the Raspberry Pi Pico 2.

The objective is to extract pulsatile photoplethysmography (PPG) waveforms while minimizing numerical error, frequency-dependent phase distortion, and computational overhead.

See [`max30102-cpp-driver`](max30102-cpp-driver/).

#### Signal Processing Pipeline

- Independent red and infrared signal processing at 100 Hz.
- Adaptive offset exponential moving average (EMA) for baseline estimation and AC extraction.
- 381-tap symmetric equiripple FIR filtering.
- Circular-buffer-based filter implementation.
- Continuous streaming of raw and filtered measurements over USB CDC.
- Host-side waveform visualization and prototype pulse rate estimation.

#### Filter Design and Selection

Evaluated EMA, Butterworth IIR, and FIR filtering approaches using analytical frequency responses, synthetic physiological signals, and C++ implementations.

Design investigations included:

- Z-transforms and pole-zero analysis.
- Frequency response and group delay.
- Butterworth second-order sections using direct form II transposed.
- FIR windowing and equiripple optimization.
- Filter length and transition-band trade-offs.
- Float32 coefficient quantization.
- Pulse morphology distortion.

The symmetric FIR architecture was selected because preserving relative harmonic phase is important for subsequent PPG morphology analysis.

Although the Butterworth filter offers lower latency and computational cost, its frequency-dependent group delay can distort waveform morphology.

The selected FIR filter introduces a fixed group delay of 1.9 seconds at 100 Hz.

#### Numerical Precision

PPG measurements contain a relatively large DC component compared with their pulsatile AC component.

Investigated floating-point precision limitations associated with processing small physiological variations superimposed on large optical baselines.

Implemented an adaptive offset EMA that represents the estimated baseline relative to a reference value. The reference is periodically recentered to limit the magnitude of internal state variables.

This approach reduces numerical error while preserving the represented baseline during reference updates.

#### Embedded Computational Optimization

Implemented and compared three symmetric FIR circular-buffer indexing strategies:

- Modulo-based indexing.
- Conditional-subtraction indexing.
- Power-of-two buffer indexing using bit masking.

Examined compiler-generated ARM Cortex-M33 assembly and benchmarked execution time directly on the RP2350.

The conditional-subtraction implementation was selected because it reduced execution time relative to modulo indexing without requiring the additional memory of a power-of-two history buffer.

#### Quantitative Engineering Results

| Metric | Measured or calculated result |
|---|---:|
| Sampling frequency | 100 Hz |
| FIR filter length | 381 taps |
| FIR group delay | 1.9 s |
| Maximum gain error at tested harmonics (1.2–6 Hz) | 0.724% |
| Group-delay dispersion at tested harmonics | 1.69 ms |
| Synthetic harmonic morphology reconstruction NRMSE | 1.33% |
| Lower stopband maximum gain | −43.39 dB |
| Upper stopband maximum gain | −43.24 dB |
| Modulo FIR average execution time | 35.08 µs/sample |
| Conditional-subtraction FIR average execution time | 27.78 µs/sample |
| Execution-time reduction | 20.8% |
| Estimated dual-channel FIR processing utilization | 0.56% |
| FIR history storage per channel | 1,524 bytes |
| Numerical mismatches across three FIR implementations | 0 / 6,000 samples per test |

Frequency-response and morphology results characterize the combined EMA–FIR pipeline using analytical and synthetic test signals.

Execution-time measurements were obtained from standalone on-device benchmarks. The utilization estimate excludes acquisition, EMA processing, RTOS scheduling, and serial communication.

These measurements do not establish worst-case execution time or clinical performance.

#### Live PPG Visualization

A Python application receives continuous raw and filtered red and infrared PPG measurements from the microcontroller.

The application provides:

- Rolling waveform visualization using Matplotlib.
- USB serial communication using PySerial.
- Compensation for the FIR filter's fixed group delay.
- Infrared waveform inversion for positive-going pulse visualization.
- Host-side peak detection using SciPy.
- Prototype pulse rate estimation from interbeat intervals.

The firmware performs baseline removal and FIR filtering. Peak detection and pulse rate estimation currently execute on the host computer.

![Live PPG acquisition and signal processing](max30102-cpp-driver/docs/images/live_ppg.png)

*Live red and infrared PPG acquisition at 100 Hz,
with embedded baseline removal and FIR filtering,
host-side systolic peak detection, and prototype
pulse rate estimation.*

#### Verification and Reproducibility

The project includes C++ test programs and Python analysis scripts covering:

- EMA step and frequency responses.
- Butterworth frequency response and group delay.
- FIR impulse response and convolution accuracy.
- Floating-point precision characterization.
- Synthetic PPG morphology preservation.
- Filter coefficient generation.
- On-device execution-time benchmarking.
- Sample-by-sample numerical comparison of FIR implementations.

Analysis scripts are available in [`analysis/`](max30102-cpp-driver/analysis/).

Generated executables, assembly listings, and numerical CSV outputs are excluded from version control. The corresponding source programs are retained.

#### Current Limitations

- The FIR filter introduces 1.9 seconds of latency.
- End-to-end sample-loss detection is not yet complete.
- Worst-case execution time and scheduling latency have not been established.
- Task stack utilization has not yet been fully characterized.
- Pulse detection remains susceptible to motion artifacts and changes in signal amplitude.
- Physiological feature extraction has not been clinically validated.

#### Next Steps

- Implement causal systolic peak detection in embedded C++.
- Develop adaptive pulse detection and signal-quality assessment.
- Implement acquisition sequence numbering and improved FIFO overflow diagnostics.
- Extract pulse morphology and vascular waveform features.
- Evaluate embedded machine learning for biomedical signal analysis.
- Investigate multicore processing on the RP2350.

This project is an educational biomedical engineering prototype and is not intended for clinical diagnosis or patient monitoring.

## Development Environment

Development is performed on macOS using Visual Studio Code, Clang, CMake, the Raspberry Pi Pico SDK, and a Raspberry Pi Pico 2.

Early exercises use hardware-independent simulations to develop and test firmware concepts before transferring those concepts to physical microcontroller hardware.

Current hardware includes:

* Raspberry Pi Pico 2
* Breadboard
* Push button
* Potentiometer
* Jumper wires
* MAX30102 pulse oximeter / heart-rate sensor module

USB CDC serial communication is used for host-side debugging and diagnostic output.

## Roadmap

### Completed

- C/C++ fundamentals and embedded programming exercises
- GPIO interrupts, timers, and ADC acquisition
- SPSC ring buffers and atomic synchronization
- Pico 2 hardware integration
- USB CDC streaming and Python visualization
- Register-level I2C communication with the MAX30102
- MAX30102 configuration and FIFO acquisition
- Interrupt-driven Red/IR PPG acquisition
- FreeRTOS integration on the RP2350
- Direct-to-task notifications
- Priority-based task scheduling
- Producer-consumer communication using FreeRTOS queues
- EMA baseline estimation and AC extraction
- Z-transform and pole-zero analysis
- Butterworth IIR and equiripple FIR filter design
- Filter frequency-response and group-delay comparisons
- Adaptive offset EMA for numerical precision
- ARM Cortex-M33 assembly analysis
- On-device FIR execution-time benchmarking
- Real-time dual-channel PPG signal processing
- Live PPG waveform visualization
- Host-side prototype pulse rate estimation

### In Progress

- Causal systolic peak detection
- Adaptive pulse detection thresholds
- Embedded pulse rate estimation

### Planned

- PPG signal-quality assessment
- End-to-end sample-loss detection
- PPG waveform morphology analysis
- Vascular waveform feature extraction
- Worst-case execution-time and scheduling-latency analysis
- Stack and memory usage analysis
- SpO2 estimation and calibration considerations
- UART, SPI, and DMA
- RP2350 multicore processing
- Embedded machine learning
- Biomedical-device capstone project
