#include <cstdio>
#include <cmath>
#include <array>

#include "SymmetricFIR.hpp"

int main() {
    const SymmetricFIR<5>::Coefficients coefficients = {
        0.1f, 0.2f, 0.4f
    };

    SymmetricFIR<5> filter(coefficients);

    const std::array<float, 10> expected = {
        0.1f,
        0.2f,
        0.4f,
        0.2f,
        0.1f,
        0.0f,
        0.0f,
        0.0f,
        0.0f,
        0.0f
    };

    constexpr float tolerance = 1e-6f;

    float max_error = 0.0f;

    std::printf("Sample, Input, Output, Expected, Error\n");

    for (std::size_t n = 0; n < expected.size(); ++n) {
        const float input = (n == 0) ? 1.0f : 0.0f;

        const float output = filter.process(input);

        const float error = std::fabs(
            output - expected[n]
        );

        std::printf(
            "%zu, %.6f, %.6f, %.6f, %.9e\n",
            n, input, output, expected[n], error
        );

        if (!std::isfinite(output)) {
            std::printf("FAIL: Non-finite output\n");
            return 1;
        }

        if (error > max_error) {
            max_error = error;
        }
    }

    std::printf("Maximum error: %.9e\n", max_error);

    if (max_error > tolerance) {
        std::printf("FAIL\n");
        return 1;
    }

    std::printf("PASS\n");
    return 0;
}