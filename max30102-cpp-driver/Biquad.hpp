
#pragma once

class Biquad {
public:
    struct Coefficients {
        float b0;
        float b1;
        float b2;
        float a1;
        float a2;
    };

    explicit Biquad(const Coefficients& coefficients)
        : coeffs_(coefficients) {}

    float process(float x) {
        const float y = coeffs_.b0 * x + s1_;

        const float new_s1 =
            coeffs_.b1 * x - coeffs_.a1 * y + s2_;

        const float new_s2 =
            coeffs_.b2 * x - coeffs_.a2 * y;

        s1_ = new_s1;
        s2_ = new_s2;

        return y;
    }

    void reset() {
        s1_ = 0.0f;
        s2_ = 0.0f;
    }

private:
    Coefficients coeffs_;
    float s1_ = 0.0f;
    float s2_ = 0.0f;
};
