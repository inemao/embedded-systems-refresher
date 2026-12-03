#include <cstdio>
#include <cmath>
#include <array>

#include "SymmetricFIR.hpp"

int main() {
    constexpr std::size_t N = 5;

    const SymmetricFIR<N>::Coefficients coefficients = {
        0.1f, 0.2f, 0.4f
    };

    SymmetricFIR<N> filter(coefficients);
    SymmetricFIR<N> fresh_filter(coefficients);

    // Populate the filter's sample history
    for (std::size_t n = 0; n < 7; ++n) {
        filter.process(static_cast<float>(n + 1));
    }

    // Reset the previously used filter
    filter.reset();

    const std::array<float, 10> inputs = {
        1.0f, 2.0f, -3.0f, 4.0f, -5.0f,
        6.0f, 0.5f, -0.7f, 1.3f, 2.9f
    };

    float max_error = 0.0f;

    std::printf(
        "Sample, Reset filter, Fresh filter, Error\n"
    );

    for (std::size_t n = 0; n < inputs.size(); ++n) {

        const float output =
            filter.process(inputs[n]);

        const float reference =
            fresh_filter.process(inputs[n]);

        const float error =
            std::fabs(output - reference);

        std::printf(
            "%zu, %.9f, %.9f, %.9e\n",
            n, output, reference, error
        );

        if (!std::isfinite(output) ||
            !std::isfinite(reference)) {
            std::printf("FAIL: Non-finite output\n");
            return 1;
        }

        if (error > max_error) {
            max_error = error;
        }
    }

    std::printf(
        "Maximum error: %.9e\n", max_error
    );

    if (max_error != 0.0f) {
        std::printf("FAIL\n");
        return 1;
    }

    std::printf("PASS\n");
    return 0;
}