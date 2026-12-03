
#pragma once

#include <array>
#include <cstddef>
#include "Biquad.hpp"

template <std::size_t N>
class BiquadCascade {
public:
    explicit BiquadCascade(
        const std::array<Biquad, N>& sections
    ) : sections_(sections) {}

    float process(float x) {
        for (auto& section : sections_) {
            x = section.process(x);
        }

        return x;
    }

    void reset() {
        for (auto& section : sections_) {
            section.reset();
        }
    }

private:
    std::array<Biquad, N> sections_;
};
