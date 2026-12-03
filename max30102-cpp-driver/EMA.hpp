
#pragma once

class EMA {
public:
    explicit EMA(float alpha)
        : alpha_(alpha) {}

    float process(float x) {
        if (!initialized_) {
            value_ = x;
            initialized_ = true;
        } else {
            value_ += alpha_ * (x - value_);
        }

        return value_;
    }

    void reset() {
        value_ = 0.0f;
        initialized_ = false;
    }

private:
    float alpha_;
    float value_ = 0.0f;
    bool initialized_ = false;
};
