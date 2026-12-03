
#pragma once

#include <cmath>
#include <cstdint>

class AdaptiveOffsetEMA {
public:
    explicit AdaptiveOffsetEMA(
        float alpha,
        float threshold = 1024.0f
    )
    : alpha_(alpha),
      threshold_(threshold) {}

    float process(float x) {
        if (!initialized_) {
            reference_ = x;
            deviation_ = 0.0f;
            initialized_ = true;
        }

        const float shifted = x - reference_;

        deviation_ += alpha_ * (shifted - deviation_);

        // Adaptively re-center the recursive state.
        if (std::fabs(deviation_) >= threshold_) {
            const float new_reference =
                reference_ + deviation_;

            deviation_ += reference_ - new_reference;

            reference_ = new_reference;
            ++recenter_count_;
        }

        return (x - reference_) - deviation_;
    }

    float baseline() const {
        return reference_ + deviation_;
    }

    std::uint32_t recenter_count() const {
        return recenter_count_;
    }

    void reset() {
        reference_ = 0.0f;
        deviation_ = 0.0f;
        recenter_count_ = 0;
        initialized_ = false;
    }

private:
    float alpha_;
    float reference_ = 0.0f;
    float deviation_ = 0.0f;
    float threshold_;
    std::uint32_t recenter_count_ = 0;
    bool initialized_ = false;
};
