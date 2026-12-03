
#include <cstdio>
#include <array>
#include <cmath>
#include "BiquadCascade.hpp"
#include "AdaptiveOffsetEMA.hpp"

int main() {
    const std::array<Biquad, 4> sections = {{
        Biquad({
            4.348341841e-03f,
            8.696683683e-03f,
            4.348341841e-03f,
           -1.089901924e+00f,
            3.195559382e-01f
        }),

        Biquad({
            1.000000000e+00f,
            2.000000000e+00f,
            1.000000000e+00f,
           -1.338876247e+00f,
            6.495220661e-01f
        }),

        Biquad({
            1.000000000e+00f,
           -2.000000000e+00f,
            1.000000000e+00f,
           -1.963969469e+00f,
            9.643560648e-01f
        }),

        Biquad({
            1.000000000e+00f,
           -2.000000000e+00f,
            1.000000000e+00f,
           -1.985917449e+00f,
            9.862758517e-01f
        })
    }};

    BiquadCascade<4> filter(sections);
   AdaptiveOffsetEMA baseline(0.001f, 512.0f);

    std::printf("sample,input,dc,centered,output\n");

    for (int n = 0; n < 2000; ++n) {
        constexpr float fs = 100.0f;
        constexpr float pi = 3.14159265358979323846f;

        const float t = static_cast<float>(n) / fs;

        const float input = 100000.0f +
            500.0f * std::sin(2.0f * pi * 1.2f * t);
        const float centered_input = baseline.process(input);
        const float dc = baseline.baseline();

        const float output = filter.process(centered_input);

        std::printf("%d,%.9e,%.9e,%.9e,%.9e\n",
            n, input, dc, centered_input, output);
    }

    return 0;
}
