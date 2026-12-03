
#include <cstdio>
#include <cmath>
#include <array>
#include "AdaptiveOffsetEMA.hpp"

int main() {
    constexpr float alpha = 0.001f;
    constexpr float fs = 100.0f;
    constexpr float pi = 3.14159265358979323846f;
    constexpr int num_samples = 6000;

    constexpr std::array<float, 6> thresholds = {
        128.0f,
        256.0f,
        512.0f,
        1024.0f,
        2048.0f,
        4096.0f
    };

    std::array<AdaptiveOffsetEMA, 6> filters = {{
        AdaptiveOffsetEMA(alpha, thresholds[0]),
        AdaptiveOffsetEMA(alpha, thresholds[1]),
        AdaptiveOffsetEMA(alpha, thresholds[2]),
        AdaptiveOffsetEMA(alpha, thresholds[3]),
        AdaptiveOffsetEMA(alpha, thresholds[4]),
        AdaptiveOffsetEMA(alpha, thresholds[5])
    }};

    std::array<double, 6> max_errors = {};

    double dc_ref = 0.0;

    for (int n = 0; n < num_samples; ++n) {
        const float t = static_cast<float>(n) / fs;

        const float dc = 100000.0f +
            50000.0f * (t / 60.0f);

        const float input = dc +
            500.0f * std::sin(2.0f * pi * 1.2f * t);

        // Double-precision reference
        if (n == 0) {
            dc_ref = static_cast<double>(input);
        } else {
            dc_ref += static_cast<double>(alpha) *
                (static_cast<double>(input) - dc_ref);
        }

        const double centered_ref =
            static_cast<double>(input) - dc_ref;

        // Evaluate every threshold
        for (std::size_t i = 0; i < filters.size(); ++i) {
            const float output = filters[i].process(input);

            const double error =
                std::fabs(output - centered_ref);

            if (!std::isfinite(error)) {
                std::printf("FAIL: Non-finite error\n");
                return 1;
            }

            if (error > max_errors[i]) {
                max_errors[i] = error;
            }
        }
    }

    std::printf(
        "Threshold,Max error,Re-centering count,Frequency\n"
    );

    for (std::size_t i = 0; i < filters.size(); ++i) {
        const auto count = filters[i].recenter_count();

        const double frequency =
            100.0 * count / num_samples;

        std::printf("%.0f,%.9e,%u,%.4f%%\n",
                    thresholds[i],
                    max_errors[i],
                    static_cast<unsigned>(count),
                    frequency);
    }

    return 0;
}
