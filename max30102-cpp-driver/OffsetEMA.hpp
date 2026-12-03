
#pragma once

class OffsetEMA {
public:
    explicit OffsetEMA(float alpha)
        : alpha_(alpha) {}

    float process(float x) {
        if (!initialized_) {
            reference_ = x;
            deviation_ = 0.0f;
            initialized_ = true;
        }

        const float shifted = x - reference_;

        deviation_ += alpha_ * (shifted - deviation_);

        return shifted - deviation_;
    }

    float baseline() const {
        return reference_ + deviation_;
    }

    void reset() {
        reference_ = 0.0f;
        deviation_ = 0.0f;
        initialized_ = false;
    }

private:
    float alpha_;
    float reference_ = 0.0f;
    float deviation_ = 0.0f;
    bool initialized_ = false;
};
