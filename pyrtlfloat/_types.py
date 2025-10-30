from enum import Enum
from dataclasses import dataclass

class RoundingMode(Enum):
  TRUNCATE = 1
  ROUND_TO_NEAREST_TIES_TO_EVEN = 2

@dataclass(frozen=True)
class FPTypeProperties:
  num_exponent_bits: int
  num_mantissa_bits: int

class FloatingPointType(Enum):
  BFLOAT16 = FPTypeProperties(num_exponent_bits=8, num_mantissa_bits=7)
  FLOAT16 = FPTypeProperties(num_exponent_bits=5, num_mantissa_bits=10)
  FLOAT32 = FPTypeProperties(num_exponent_bits=8, num_mantissa_bits=23)
  FLOAT64 = FPTypeProperties(num_exponent_bits=11, num_mantissa_bits=52)

class PyrtlFloatException(Exception):
  pass