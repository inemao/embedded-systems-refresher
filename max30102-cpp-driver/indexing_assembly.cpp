#include <cstdint>

extern "C" {

std::uint32_t variable_modulo(
    std::uint32_t x,
    std::uint32_t n
) {
    return x % n;
}

std::uint32_t power_of_two_modulo(
    std::uint32_t x
) {
    return x % 512;
}

std::uint32_t constant_modulo(
    std::uint32_t x
) {
    return x % 381;
}

std::uint32_t conditional_subtraction(
    std::uint32_t x
) {
    if (x >= 381) {
        x -= 381;
    }

    return x;
}

}