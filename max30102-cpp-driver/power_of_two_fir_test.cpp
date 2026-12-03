#include <cstdio>
#include <cmath>
#include <cstddef>

#include "SymmetricFIR.hpp"
#include "PowerOfTwoFIR.hpp"
#include "FIRCoefficients.hpp"

int main() {
    SymmetricFIR<ppg::fir_taps>
        original(ppg::fir_coefficients);

    PowerOfTwoFIR<ppg::fir_taps>
        optimized(ppg::fir_coefficients);

    constexpr float fs = 100.0f;
    constexpr float pi = 3.14159265358979323846f;
    constexpr std::size_t num_samples = 6000;

    float max_error = 0.0f;
    std::size_t mismatch_count = 0;

    for (std::size_t n = 0; n < num_samples; ++n) {
        const float t = static_cast<float>(n) / fs;

        const float input =
              5000.0f * std::sin(2.0f * pi * 0.1f * t)
            +  500.0f * std::sin(2.0f * pi * 1.2f * t)
            +  250.0f * std::sin(2.0f * pi * 2.4f * t);

        const float y_original = original.process(input);
        const float y_optimized = optimized.process(input);

        if (!std::isfinite(y_original) ||
            !std::isfinite(y_optimized)) {
            std::printf("Non-finite output at sample %zu\n", n);
            return 1;
        }

        const float error =
            std::fabs(y_original - y_optimized);

        if (error > max_error) {
            max_error = error;
        }

        if (y_original != y_optimized) {
            ++mismatch_count;
        }
    }

    std::printf("Samples tested: %zu\n", num_samples);
    std::printf("Maximum error: %.9e\n", max_error);
    std::printf("Mismatched samples: %zu\n", mismatch_count);

    if (mismatch_count == 0) {
        std::printf("PASS\n");
        return 0;
    }

    std::printf("FAIL\n");
    return 1;
}