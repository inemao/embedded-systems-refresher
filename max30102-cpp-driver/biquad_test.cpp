
#include <cstdio>
#include <cmath>
#include "Biquad.hpp"
#include "BiquadCascade.hpp"

int main() {
    std::printf("Size of float: %zu bytes\n",
            sizeof(float));

    std::printf("Size of Biquad: %zu bytes\n",
            sizeof(Biquad));

    std::printf("Size of BiquadCascade<4>: %zu bytes\n",
            sizeof(BiquadCascade<4>));

    Biquad::Coefficients coefficients = {
        0.1f,   // b0
        0.0f,   // b1
        0.0f,   // b2
       -1.5f,   // a1
        0.56f   // a2
    };

    Biquad filter(coefficients);

    float max_error = 0.0f;

    for (int n = 0; n < 20; ++n) {
        float input = (n == 0) ? 1.0f : 0.0f;
        float output = filter.process(input);

        const float expected =
        std::pow(0.8, n + 1) -
        std::pow(0.7, n + 1);

        const float error = std::fabs(output - expected);

        if (error > max_error) {
            max_error = error;
        }

        std::printf(
            "n=%2d, input=%6.3f, output=%10.6f\n",
            n, input, output
        );
    }

    std::printf("Maximum error: %.9e\n", max_error);

    constexpr float tolerance = 1e-6f;

    if (max_error > tolerance) {
        std::printf("FAIL\n");
        return 1;
    }

    std::printf("PASS\n");
    return 0;
}
