
#include <cstdio>
#include <cmath>
#include "EMA.hpp"
#include "OffsetEMA.hpp"
#include "AdaptiveOffsetEMA.hpp"

int main() {
    constexpr float alpha = 0.001f;
    constexpr float fs = 100.0f;
    constexpr float pi = 3.14159265358979323846f;

    EMA original(alpha);
    OffsetEMA offset(alpha);
    AdaptiveOffsetEMA adaptive(alpha, 1024.0f);

    double dc_ref = 0.0;

    double max_original_error = 0.0;
    double max_offset_error = 0.0;
    double max_adaptive_error = 0.0;

   for (int n = 0; n < 6000; ++n) {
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

        // Original EMA
        const float dc_original = original.process(input);

        const float centered_original = input - dc_original;

        // Offset-based EMA
        const float centered_offset = offset.process(input);
        const float centered_adaptive = adaptive.process(input);

        // Calculate errors
        const double original_error =
            std::fabs(centered_original - centered_ref);

        const double offset_error =
            std::fabs(centered_offset - centered_ref);

        const double adaptive_error =
            std::fabs(centered_adaptive - centered_ref);

        if (original_error > max_original_error) {
            max_original_error = original_error;
        }

        if (offset_error > max_offset_error) {
            max_offset_error = offset_error;
        }

        if (adaptive_error > max_adaptive_error) {
            max_adaptive_error = adaptive_error;
        }
    }

    std::printf("Original EMA maximum error: %.9e\n",
                max_original_error);

    std::printf("Offset EMA maximum error: %.9e\n",
                max_offset_error);

    std::printf("Improvement factor: %.2fx\n",
                max_original_error / max_offset_error);

    std::printf("Adaptive EMA maximum error: %.9e\n",
            max_adaptive_error);

    std::printf("Adaptive vs original improvement: %.2fx\n",
            max_original_error / max_adaptive_error);

    std::printf("Adaptive vs fixed offset improvement: %.2fx\n",
            max_offset_error / max_adaptive_error);

    std::printf("Re-centering operations: %u\n",
        static_cast<unsigned>(adaptive.recenter_count()));

    std::printf("Re-centering frequency: %.4f%%\n",
        100.0 * adaptive.recenter_count() / 6000.0);

    return 0;
}
