
#include <cstdio>
#include <cmath>
#include "EMA.hpp"

int main() {
    constexpr float alpha = 0.001f;

    EMA filter(alpha);

    // Initialize the baseline to zero.
    filter.process(0.0f);

    float max_error = 0.0f;

    // Apply a unit step for 50 seconds at 100 Hz.
    for (int n = 0; n < 5000; ++n) {
        const float output = filter.process(1.0f);

        const double expected =
            1.0 - std::pow(
                1.0 - static_cast<double>(alpha),
                n + 1
            );

        const float error =
            std::fabs(output - expected);

        if (!std::isfinite(error)) {
            std::printf("FAIL: Non-finite error\n");
            return 1;
        }

        if (error > max_error) {
            max_error = error;
        }
    }

    std::printf("Maximum error: %.9e\n", max_error);

    constexpr float tolerance = 1e-4f;

    if (max_error > tolerance) {
        std::printf("FAIL\n");
        return 1;
    }

    std::printf("PASS\n");
    return 0;
}
