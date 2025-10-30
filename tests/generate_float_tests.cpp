#include <iostream>
#include <fstream>
#include <random>
#include <cstdint>
#include <cstring>
#include <limits>
#include <cmath>
extern "C" {
#include "softfloat.h"
}

bool is_denormal(float32_t f) {
  uint32_t exp = (f.v >> 23) & 0xFF;
  uint32_t frac = f.v & 0x7FFFFF;
  return (exp == 0) && (frac != 0);
}

int main() {
  softfloat_roundingMode = softfloat_round_minMag;
  float32_t something;
  something.v = 0x7F800001; // just a random float32_t value
  float32_t other;
  float32_t result = f32_add(something, other);

  // Seed random number generator
  std::mt19937 gen(42);

  // Open CSV file
  std::ofstream csv("tests/multiply_test_cases.csv");
  if (!csv.is_open()) {
    std::cerr << "Failed to open file\n";
    return 1;
  }

  csv << "operand_a,operand_b,mult_result,add_result,sub_result\n";

  for (int i = 0; i < 1000000; ++i) {

    // Generate two random 32-bit integers
    uint32_t a_bits = gen();
    uint32_t b_bits = gen();

    // Convert bits to floats
    float32_t a, b;
    a.v = a_bits;
    b.v = b_bits;

    // Flush denormal operands to zero
    if (is_denormal(a)) {
      a.v = (a.v & 0x80000000); // keep sign, set rest to zero
    }
    if (is_denormal(b)) {
      b.v = (b.v & 0x80000000); // keep sign, set rest to zero
    }

    float32_t mult_result = f32_mul(a, b);
    float32_t add_result = f32_add(a, b);
    float32_t sub_result = f32_sub(a, b);

    // Flush denormal result to zero
    if (is_denormal(mult_result)) {
      mult_result.v = (mult_result.v & 0x80000000); // keep sign, set rest to zero
    }
    if (is_denormal(add_result)) {
      add_result.v = (add_result.v & 0x80000000); // keep sign, set rest to zero
    }
    if (is_denormal(sub_result)) {
      sub_result.v = (sub_result.v & 0x80000000); // keep sign, set rest to zero
    }

    // Write operands and results as integers
    csv << a_bits << "," << b_bits << "," << mult_result.v << "," << add_result.v << "," << sub_result.v << "\n";
  }

  csv.close();
  std::cout << "CSV file generated.\n";

  return 0;
}
