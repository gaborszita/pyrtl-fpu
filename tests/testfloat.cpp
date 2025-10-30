#include <iostream>
#include <cstring>
#include <cstdint>
#include <cfenv>

#pragma STDC FENV_ACCESS ON

int main()
{
    std::fesetround(FE_TOWARDZERO);
    uint32_t a_bits = 2448394087;
    uint32_t b_bits = 302434989;
    
    float a, b;
    std::memcpy(&a, &a_bits, sizeof(float));
    std::memcpy(&b, &b_bits, sizeof(float));

    uint32_t a_sign = (a_bits >> 31) & 0x1;
    uint32_t a_exponent = (a_bits >> 23) & 0xFF;
    uint32_t a_mantissa = a_bits & 0x7FFFFF;
    uint32_t b_sign = (b_bits >> 31) & 0x1;
    uint32_t b_exponent = (b_bits >> 23) & 0xFF;
    uint32_t b_mantissa = b_bits & 0x7FFFFF;

    std::cout << "a: sign=" << a_sign << " exponent=" << std::bitset<8>(a_exponent) << " mantissa=" << std::bitset<23>(a_mantissa) << std::endl;
    std::cout << "b: sign=" << b_sign << " exponent=" << std::bitset<8>(b_exponent) << " mantissa=" << std::bitset<23>(b_mantissa) << std::endl;

    float result = a + b;
    
    uint32_t result_bits;
    std::memcpy(&result_bits, &result, sizeof(float));
    
    uint32_t result_sign = (result_bits >> 31) & 0x1;
    uint32_t result_exponent = (result_bits >> 23) & 0xFF;
    uint32_t result_mantissa = result_bits & 0x7FFFFF;
    std::cout << "result: sign=" << result_sign << " exponent=" << std::bitset<8>(result_exponent) << " mantissa=" << std::bitset<23>(result_mantissa) << std::endl;

    return 0;
}