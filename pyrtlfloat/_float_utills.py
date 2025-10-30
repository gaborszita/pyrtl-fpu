import pyrtl
from ._types import FPTypeProperties


class FloatUtils:

  def __init__(self, fp_property: FPTypeProperties) -> None:
    self._num_exp_bits = fp_property.num_exponent_bits
    self._num_mant_bits = fp_property.num_mantissa_bits

  def get_sign(self, wire: pyrtl.WireVector) -> pyrtl.WireVector:
    return wire[self._num_mant_bits + self._num_exp_bits]

  def get_exponent(self, wire: pyrtl.WireVector) -> pyrtl.WireVector:
    start = self._num_mant_bits
    end = self._num_mant_bits + self._num_exp_bits
    return wire[start:end]

  def get_mantissa(self, wire: pyrtl.WireVector) -> pyrtl.WireVector:
    return wire[:self._num_mant_bits]

  def is_zero(self, wire: pyrtl.WireVector) -> pyrtl.WireVector:
    return (self.get_mantissa(wire) == 0) & (self.get_exponent(wire) == 0)

  def is_inf(self, wire: pyrtl.WireVector) -> pyrtl.WireVector:
    return (self.get_mantissa(wire) == 0) & (
        self.get_exponent(wire) == (1 << self._num_exp_bits) - 1)

  def is_denormalized(self, wire: pyrtl.WireVector) -> pyrtl.WireVector:
    return (self.get_mantissa(wire) != 0) & (self.get_exponent(wire) == 0)

  def is_NaN(self, wire: pyrtl.WireVector) -> pyrtl.WireVector:
    return (self.get_mantissa(wire) != 0) & (
        self.get_exponent(wire) == (1 << self._num_exp_bits) - 1)

  def make_denormals_zero(self, wire: pyrtl.WireVector) -> pyrtl.WireVector:
    out = pyrtl.WireVector(bitwidth=self._num_mant_bits + self._num_exp_bits + 1)
    with pyrtl.conditional_assignment:
      with self.get_exponent(wire) == 0:
        out |= pyrtl.concat(
            self.get_sign(wire),
            self.get_exponent(wire),
            pyrtl.Const(0, bitwidth=self._num_mant_bits),
        )
      with pyrtl.otherwise:
        out |= wire
    return out

  def make_output_inf(self, exponent: pyrtl.WireVector,
                       mantissa: pyrtl.WireVector) -> None:
    exponent |= (1 << self._num_exp_bits) - 1
    mantissa |= 0

  def make_output_NaN(self, exponent: pyrtl.WireVector,
                       mantissa: pyrtl.WireVector) -> None:
    exponent |= (1 << self._num_exp_bits) - 1
    mantissa |= 1 << (self._num_mant_bits - 1)

  def make_output_zero(self, exponent: pyrtl.WireVector,
                        mantissa: pyrtl.WireVector) -> None:
    exponent |= 0
    mantissa |= 0
  
  def make_output_largest_finite_number(self, exponent: pyrtl.WireVector,
                        mantissa: pyrtl.WireVector) -> None:
    exponent |= (1 << self._num_exp_bits) - 2
    mantissa |= (1 << self._num_mant_bits) - 1