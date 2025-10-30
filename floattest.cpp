#include <iostream>
#include <cstdint>
#include <cstring>
#include <bitset>
#include <cfenv>

#pragma STDC FENV_ACCESS ON 

int main() {
    std::fesetround(FE_DOWNWARD);
    uint32_t sign_a = 0;
    uint32_t exponent_a = 127 + 10;
    uint32_t mantissa_a = 0b001000001;
    uint32_t bits_a = (sign_a << 31) | (exponent_a << 23) | mantissa_a;
    float a;
    std::memcpy(&a, &bits_a, sizeof(a));
    std::cout << "a: " << std::bitset<32>(bits_a) << std::endl;
    
    uint32_t sign_b = 0;
    uint32_t exponent_b = 127 + 9;
    uint32_t mantissa_b = 0b000000010;
    uint32_t bits_b = (sign_b << 31) | (exponent_b << 23) | mantissa_b;
    float b;
    std::memcpy(&b, &bits_b, sizeof(b));
    std::cout << "b: " << std::bitset<32>(bits_b) << std::endl;

    float c = a - b;
    uint32_t bits_c;
    std::memcpy(&bits_c, &c, sizeof(bits_c));
    
    std::bitset<32> bits(bits_c);
    std::cout << bits << "\n";
    
    uint32_t sign     = (bits_c >> 31) & 0x1;
    uint32_t exponent = (bits_c >> 23) & 0xFF;
    uint32_t mantissa = bits_c & 0x7FFFFF;
    
    std::cout << "result exponent: " << exponent << " mantissa: " << std::bitset<23>(mantissa) << std::endl;

    return 0;
}