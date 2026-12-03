
#include <cstdio>
#include <cmath>

#include "SymmetricFIR.hpp"
#include "FIRCoefficients.hpp"

int main() {
    SymmetricFIR<ppg::fir_taps> raw_filter(
        ppg::fir_coefficients
    );

    SymmetricFIR<ppg::fir_taps> centered_filter(
        ppg::fir_coefficients
    );

    constexpr float fs = 100.0f;
    constexpr float pi = 3.14159265358979323846f;
    constexpr float baseline = 100000.0f;
    constexpr float amplitude = 500.0f;
    constexpr float frequency = 1.2f;

    constexpr std::size_t num_samples = 2000;

    std::printf(
        "sample,raw,centered,raw_output,centered_output\n"
    );

    for (std::size_t n = 0; n < num_samples; ++n) {

        const float t =
            static_cast<float>(n) / fs;

        const float raw =
            baseline + amplitude *
            std::sin(2.0f * pi * frequency * t);

        const float centered = raw - baseline;

        const float raw_output =
            raw_filter.process(raw);

        const float centered_output =
            centered_filter.process(centered);

        std::printf(
            "%zu,%.9e,%.9e,%.9e,%.9e\n",
            n,
            raw,
            centered,
            raw_output,
            centered_output
        );
    }

    return 0;
}
