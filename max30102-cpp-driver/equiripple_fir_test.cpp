#include <cstdio>

#include "SymmetricFIR.hpp"
#include "FIRCoefficients.hpp"

int main() {
    SymmetricFIR<ppg::fir_taps> filter(
        ppg::fir_coefficients
    );

    constexpr std::size_t num_samples = 2000;

    std::printf("sample,input,output\n");

    for (std::size_t n = 0; n < num_samples; ++n) {

        const float input =
            (n == 0) ? 1.0f : 0.0f;

        const float output = filter.process(input);

        std::printf(
            "%zu,%.9e,%.9e\n",
            n, input, output
        );
    }

    return 0;
}