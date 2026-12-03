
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

    const std::array<float, N> full_coefficients = {
        0.1f, 0.2f, 0.4f, 0.2f, 0.1f
    };

    const std::array<float, 12> inputs = {
        1.0f,  2.0f, -3.0f,
        4.0f, -5.0f,  6.0f,
        0.5f, -0.7f,  1.3f,
        2.9f, -4.2f,  3.1f
    };

    constexpr double tolerance = 1e-6;

    double max_error = 0.0;

    std::printf(
        "Sample, Input, Output, Reference, Error\n"
    );

    for (std::size_t n = 0; n < inputs.size(); ++n) {

        const float output = filter.process(inputs[n]);

        // Conventional convolution reference
        double reference = 0.0;

        for (std::size_t k = 0; k < N; ++k) {
            if (k <= n) {
                reference +=
                    static_cast<double>(full_coefficients[k]) *
                    static_cast<double>(inputs[n - k]);
            }
        }

        const double error = std::fabs(
            static_cast<double>(output) - reference
        );

        std::printf(
            "%zu, %.6f, %.9f, %.9f, %.9e\n",
            n, inputs[n], output, reference, error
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
