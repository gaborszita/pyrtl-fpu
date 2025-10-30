from pyrtlfloat import FloatingPointType

class FloatBuilder:
  def __init__(self, floating_point_type: FloatingPointType):
    self.num_exponent_bits = floating_point_type.value.num_exponent_bits
    self.num_mantissa_bits = floating_point_type.value.num_mantissa_bits
  
  def build(self, sign: int, exponent: int, mantissa: int) -> int:
    return (sign << (self.num_exponent_bits + self.num_mantissa_bits)) | (exponent << self.num_mantissa_bits) | mantissa
  
  def decompose(self, value: int) -> tuple[int, int, int]:
    sign = (value >> (self.num_exponent_bits + self.num_mantissa_bits)) & 0x1
    exponent = (value >> self.num_mantissa_bits) & ((1 << self.num_exponent_bits) - 1)
    mantissa = value & ((1 << self.num_mantissa_bits) - 1)
    return sign, exponent, mantissa