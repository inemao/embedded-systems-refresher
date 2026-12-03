#include <cstdio>
#include <cstdint>
#include <cmath>
#include <array>

#include "pico/stdlib.h"
#include "hardware/timer.h"
#include "hardware/clocks.h"

#include "ModuloFIR.hpp"
#include "SymmetricFIR.hpp"
#include "PowerOfTwoFIR.hpp"
#include "FIRCoefficients.hpp"

constexpr std::size_t num_samples = 6000;
constexpr float fs = 100.0f;
constexpr float pi = 3.14159265358979323846f;

static std::array<float, num_samples> inputs{};

static ModuloFIR<ppg::fir_taps>
    modulo_filter(ppg::fir_coefficients);

static SymmetricFIR<ppg::fir_taps>
    conditional_filter(ppg::fir_coefficients);

static PowerOfTwoFIR<ppg::fir_taps>
    power_of_two_filter(ppg::fir_coefficients);

int main() {
    stdio_init_all();

    sleep_ms(3000);

    // Generate input samples outside timed region.
    for (std::size_t n = 0; n < num_samples; ++n) {
        const float t = static_cast<float>(n) / fs;

        inputs[n] =
              5000.0f * std::sin(2.0f * pi * 0.1f * t)
            +  500.0f * std::sin(2.0f * pi * 1.2f * t)
            +  250.0f * std::sin(2.0f * pi * 2.4f * t);
    }

   while (true) {
    modulo_filter.reset();
    conditional_filter.reset();
    power_of_two_filter.reset();

    float max_conditional_error = 0.0f;
    float max_power_of_two_error = 0.0f;

    std::size_t conditional_mismatches = 0;
    std::size_t power_of_two_mismatches = 0;
    std::size_t nonfinite_samples = 0;

    for (std::size_t n = 0; n < num_samples; ++n) {
        const float x = inputs[n];

        const float y_modulo =
            modulo_filter.process(x);

        const float y_conditional =
            conditional_filter.process(x);

        const float y_power_of_two =
            power_of_two_filter.process(x);

        if (!std::isfinite(y_modulo) ||
            !std::isfinite(y_conditional) ||
            !std::isfinite(y_power_of_two)) {
            ++nonfinite_samples;
            continue;
        }

        const float conditional_error =
            std::fabs(y_conditional - y_modulo);

        const float power_of_two_error =
            std::fabs(y_power_of_two - y_modulo);

        if (conditional_error > max_conditional_error) {
            max_conditional_error = conditional_error;
        }

        if (power_of_two_error > max_power_of_two_error) {
            max_power_of_two_error = power_of_two_error;
        }

        if (y_conditional != y_modulo) {
            ++conditional_mismatches;
        }

        if (y_power_of_two != y_modulo) {
            ++power_of_two_mismatches;
        }
    }

    const bool pass =
        conditional_mismatches == 0 &&
        power_of_two_mismatches == 0 &&
        nonfinite_samples == 0;

    std::printf("On-device FIR equivalence test\n");
    std::printf("Samples: %zu\n", num_samples);

    std::printf("Conditional max error: %.9e\n",
        static_cast<double>(max_conditional_error));

    std::printf("Power-of-two max error: %.9e\n",
        static_cast<double>(max_power_of_two_error));

    std::printf("Conditional mismatches: %zu\n",
        conditional_mismatches);

    std::printf("Power-of-two mismatches: %zu\n",
        power_of_two_mismatches);

    std::printf("Nonfinite samples: %zu\n",
        nonfinite_samples);

    std::printf("Result: %s\n\n",
        pass ? "PASS" : "FAIL");

    sleep_ms(2000);
    }
}