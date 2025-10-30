#include <pybind11/pybind11.h>
#include <cstdint>
#include <cstring>
#include <cfenv>

#pragma STDC FENV_ACCESS ON

namespace py = pybind11;

// Multiply two floats of type T, given their bit representations
template <typename T, typename UInt>
UInt mutiply_floats_helper(UInt a_bits, UInt b_bits) {
  T a, b;
  std::memcpy(&a, &a_bits, sizeof(T));
  std::memcpy(&b, &b_bits, sizeof(T));

  T result = a * b;

  UInt result_bits;
  std::memcpy(&result_bits, &result, sizeof(T));
  return result_bits;
}

uint64_t multiply_floats(uint64_t a, uint64_t b, std::string rounding_mode,
                         std::string dtype) {
  if (rounding mode == "ROUND_TO_NEAREST_TIES_TO_EVEN") {
    std::fesetround(FE_TONEAREST);
  } else if (rounding_mode == "TRUNCATE") {
    std::fesetround(FE_TOWARDZERO);
  } else if (rounding_mode == "ROUND_UP") {
    std::fesetround(FE_UPWARD);
  } else if (rounding_mode == "ROUND_DOWN") {
    std::fesetround(FE_DOWNWARD);
  } else {
    throw std::runtime_error("Unsupported rounding mode");
  }
  if (dtype == "float16") {
    return mutiply_floats_helper<float16_t, uint16_t>(static_cast<uint16_t>(a),
                                                      static_cast<uint16_t>(b));
  } else if (dtype == "bfloat16") {
    return mutiply_floats_helper<bfloat16_t, uint16_t>(static_cast<uint16_t>(a),
                                                       static_cast<uint16_t>(b));
  } else if (dtype == "float32") {
    return mutiply_floats_helper<float32_t, uint32_t>(static_cast<uint32_t>(a),
                                                      static_cast<uint32_t>(b));
  } else if (dtype == "float64") {
    return mutiply_floats_helper<float64_t, uint64_t>(a, b);
  } else {
    throw std::runtime_error("Unsupported dtype");
  }
}

PYBIND11_MODULE(fmult, m) {
  m.def("multiply_floats", &multiply_floats,
    "Multiply two floats given their bit representations",
    py::arg("a"), py::arg("b"), py::arg("rounding_mode"), py::arg("dtype"));
}
