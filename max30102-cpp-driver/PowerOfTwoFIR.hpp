#pragma once

#include <array>
#include <cstddef>

template <std::size_t N>
class PowerOfTwoFIR {
    static_assert(N > 0,
                  "Filter length must be positive");

    static_assert(N % 2 == 1,
                  "Filter length must be odd");

public:
    static constexpr std::size_t M = (N - 1) / 2;

    static constexpr std::size_t capacity = 512;

    static_assert(
        capacity >= N,
        "History capacity must accommodate all taps"
    );

    static_assert(
        (capacity & (capacity - 1)) == 0,
        "History capacity must be a power of two"
    );

    using Coefficients = std::array<float, M + 1>;

    explicit PowerOfTwoFIR(
        const Coefficients& coefficients
    ) : coefficients_(coefficients) {}

    float process(float x) {
        // Store the newest sample
        history_[write_index_] = x;

        // Advance the write index
        write_index_ = (write_index_ + 1) % N;

        float output = 0.0f;

        // Process symmetric sample pairs
        for (std::size_t k = 0; k < M; ++k) {
            output += coefficients_[k] *
                (sample_at(k) + sample_at(N - 1 - k));
        }

        // Process the center sample
        output += coefficients_[M] * sample_at(M);

        return output;
    }

    void reset() {
        history_.fill(0.0f);
        write_index_ = 0;
    }

private:
    float sample_at(std::size_t k) const {
        std::size_t index =
            write_index_ + N - 1 - k;

        if (index >= N) {
            index -= N;
        }

        return history_[index];
    }

    const Coefficients& coefficients_;

    std::array<float, N> history_{};

    std::size_t write_index_ = 0;
};