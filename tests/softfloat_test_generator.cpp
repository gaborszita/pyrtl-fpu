#include <pybind11/pybind11.h>
#include <random>
extern "C" {
#include "softfloat.h"
}

namespace py = pybind11;

std::mt19937_64 rng;

// abbreviations from https://www.why3.org/stdlib/ieee_float.html
enum class FloatingPointType {
  FLOAT16,
  FLOAT32,
  FLOAT64
};

enum class RoundingMode {
  RNE,
  RNA,
  RTP,
  RTN,
  RTZ
};

void set_rounding_mode(RoundingMode mode) {
  switch (mode) {
    case RoundingMode::RNE:
      softfloat_roundingMode = softfloat_round_near_even;
      break;
    case RoundingMode::RNA:
      softfloat_roundingMode = softfloat_round_near_maxMag;
      break;
    case RoundingMode::RTP:
      softfloat_roundingMode = softfloat_round_max;
      break;
    case RoundingMode::RTN:
      softfloat_roundingMode = softfloat_round_min;
      break;
    case RoundingMode::RTZ:
      softfloat_roundingMode = softfloat_round_minMag;
      break;
    default:
      throw std::runtime_error("Unsupported rounding mode");
  }
}

void reset_rng() {
  rng.seed(42);
}

template <typename T>
T make_denormals_zero(T value) {
  if constexpr (std::is_same_v<T, uint16_t>) {
    uint16_t exp = (value >> 10) & 0x1F;
    uint16_t frac = value & 0x3FF;
    if (exp == 0 && frac != 0) {
      value = (value & 0x8000); // keep sign, set rest to zero
    }
  } else if constexpr (std::is_same_v<T, uint32_t>) {
    uint32_t exp = (value >> 23) & 0xFF;
    uint32_t frac = value & 0x7FFFFF;
    if (exp == 0 && frac != 0) {
      value = (value & 0x80000000); // keep sign, set rest to zero
    }
  } else if constexpr (std::is_same_v<T, uint64_t>) {
    uint64_t exp = (value >> 52) & 0x7FF;
    uint64_t frac = value & 0xFFFFFFFFFFFFF;
    if (exp == 0 && frac != 0) {
      value = (value & 0x8000000000000000); // keep sign, set rest to zero
    }
  }
  return value;
}

template <typename FP, typename FPBits, FP(*OpFunc)(FP, FP)>
std::tuple<uint64_t, uint64_t, uint64_t> generate_test_case(RoundingMode rmode) {
  set_rounding_mode(rmode);

  uint64_t a_rng = rng();
  uint64_t b_rng = rng();
  FPBits a_bits = static_cast<FPBits>(a_rng);
  FPBits b_bits = static_cast<FPBits>(b_rng);

  FP a, b;
  a.v = make_denormals_zero<FPBits>(a_bits);
  b.v = make_denormals_zero<FPBits>(b_bits);
  FP result = OpFunc(a, b);
  return std::make_tuple(a_bits, b_bits, make_denormals_zero<FPBits>(result.v));
}

std::tuple<uint64_t, uint64_t, uint64_t> generate_add_test_case(FloatingPointType ftype, RoundingMode rmode) {
  if (ftype == FloatingPointType::FLOAT16) {
    return generate_test_case<float16_t, uint16_t, f16_add>(rmode);
  } else if (ftype == FloatingPointType::FLOAT32) {
    return generate_test_case<float32_t, uint32_t, f32_add>(rmode);
  } else if (ftype == FloatingPointType::FLOAT64) {
    return generate_test_case<float64_t, uint64_t, f64_add>(rmode);
  } else {
    throw std::runtime_error("Unsupported floating point type");
  }
}

std::tuple<uint64_t, uint64_t, uint64_t> generate_sub_test_case(FloatingPointType ftype, RoundingMode rmode) {
  if (ftype == FloatingPointType::FLOAT16) {
    return generate_test_case<float16_t, uint16_t, f16_sub>(rmode);
  } else if (ftype == FloatingPointType::FLOAT32) {
    return generate_test_case<float32_t, uint32_t, f32_sub>(rmode);
  } else if (ftype == FloatingPointType::FLOAT64) {
    return generate_test_case<float64_t, uint64_t, f64_sub>(rmode);
  } else {
    throw std::runtime_error("Unsupported floating point type");
  }
}

std::tuple<uint64_t, uint64_t, uint64_t> generate_mul_test_case(FloatingPointType ftype, RoundingMode rmode) {
  if (ftype == FloatingPointType::FLOAT16) {
    return generate_test_case<float16_t, uint16_t, f16_mul>(rmode);
  } else if (ftype == FloatingPointType::FLOAT32) {
    return generate_test_case<float32_t, uint32_t, f32_mul>(rmode);
  } else if (ftype == FloatingPointType::FLOAT64) {
    return generate_test_case<float64_t, uint64_t, f64_mul>(rmode);
  } else {
    throw std::runtime_error("Unsupported floating point type");
  }
}

std::tuple<uint64_t, uint64_t, uint64_t> generate_div_test_case(FloatingPointType ftype, RoundingMode rmode) {
  if (ftype == FloatingPointType::FLOAT16) {
    return generate_test_case<float16_t, uint16_t, f16_div>(rmode);
  } else if (ftype == FloatingPointType::FLOAT32) {
    return generate_test_case<float32_t, uint32_t, f32_div>(rmode);
  } else if (ftype == FloatingPointType::FLOAT64) {
    return generate_test_case<float64_t, uint64_t, f64_div>(rmode);
  } else {
    throw std::runtime_error("Unsupported floating point type");
  }
}

PYBIND11_MODULE(softfloat_test_generator, m) {
  py::enum_<FloatingPointType>(m, "FloatingPointType")
    .value("FLOAT16", FloatingPointType::FLOAT16)
    .value("FLOAT32", FloatingPointType::FLOAT32)
    .value("FLOAT64", FloatingPointType::FLOAT64);

  py::enum_<RoundingMode>(m, "RoundingMode")
    .value("RNE", RoundingMode::RNE)
    .value("RNA", RoundingMode::RNA)
    .value("RTP", RoundingMode::RTP)
    .value("RTN", RoundingMode::RTN)
    .value("RTZ", RoundingMode::RTZ);

  m.def("reset_rng", &reset_rng);
  m.def("generate_add_test_case", &generate_add_test_case, py::arg("floating_point_type"), py::arg("rounding_mode"));
  m.def("generate_sub_test_case", &generate_sub_test_case, py::arg("floating_point_type"), py::arg("rounding_mode"));
  m.def("generate_mul_test_case", &generate_mul_test_case, py::arg("floating_point_type"), py::arg("rounding_mode"));
  m.def("generate_div_test_case", &generate_div_test_case, py::arg("floating_point_type"), py::arg("rounding_mode"));
}
