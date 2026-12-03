#include <cstdio>
#include <cmath>

#include "AdaptiveOffsetEMA.hpp"
#include "SymmetricFIR.hpp"
#include "FIRCoefficients.hpp"

int main() {
    AdaptiveOffsetEMA baseline(
        0.001f, 512.0f
    );

    SymmetricFIR<ppg::fir_taps> filter(
        ppg::fir_coefficients
    );

    constexpr float fs = 100.0f;
    constexpr float pi = 3.14159265358979323846f;

    constexpr std::size_t num_samples = 6000;

    std::printf(
        "sample,raw,dc,centered,output\n"
    );

    for (std::size_t n = 0; n < num_samples; ++n) {

        const float t =
            static_cast<float>(n) / fs;

        const float true_dc =
            100000.0f +
            5000.0f * std::sin(2.0f * pi * 0.1f * t);

        constexpr float f0 = 1.2f;

        const float theta = 2.0f * pi * f0 * t;

        const float cardiac =
            500.0f * std::sin(theta)
            + 250.0f * std::sin(2.0f * theta)
            + 125.0f * std::sin(3.0f * theta)
            +  62.5f * std::sin(4.0f * theta)
            + 31.25f * std::sin(5.0f * theta);

        const float raw = true_dc + cardiac;

        const float centered = baseline.process(raw);

        const float dc = baseline.baseline();

        const float output = filter.process(centered);

        std::printf(
            "%zu,%.9e,%.9e,%.9e,%.9e\n",
            n, raw, dc, centered, output
        );
    }

    std::fprintf(
        stderr,
        "Re-centering operations: %u\n",
        static_cast<unsigned>(baseline.recenter_count())
    );

    return 0;
}