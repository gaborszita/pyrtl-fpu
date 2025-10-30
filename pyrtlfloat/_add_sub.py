import pyrtl
from ._types import FPTypeProperties, RoundingMode
from ._float_utills import FloatUtils

class AddSubHelper:
  def __init__(self, rounding_mode: RoundingMode, fp_type_props: FPTypeProperties, float_utils: FloatUtils):
    self._rounding_mode = rounding_mode
    self._num_exp_bits = fp_type_props.num_exponent_bits
    self._num_mant_bits = fp_type_props.num_mantissa_bits
    self._total_bits = self._num_exp_bits + self._num_mant_bits + 1
    self._float_utils = float_utils

  def add(
      self,
      operand_a: pyrtl.WireVector,
      operand_b: pyrtl.WireVector
  ) -> pyrtl.WireVector:
    operand_a_daz = self._float_utils.make_denormals_zero(operand_a)
    operand_b_daz = self._float_utils.make_denormals_zero(operand_b)

    # operand_smaller is the operand with the smaller absolute value and
    # operand_larger is the operand with the larger absolute value
    operand_smaller = pyrtl.WireVector(bitwidth=self._total_bits)
    operand_larger = pyrtl.WireVector(bitwidth=self._total_bits)

    with pyrtl.conditional_assignment:
      exponent_and_mantissa_len = self._num_mant_bits + self._num_exp_bits
      with operand_a_daz[:exponent_and_mantissa_len] < operand_b_daz[:exponent_and_mantissa_len]:
        operand_smaller |= operand_a_daz
        operand_larger |= operand_b_daz
      with pyrtl.otherwise:
        operand_smaller |= operand_b_daz
        operand_larger |= operand_a_daz

    smaller_operand_sign = self._float_utils.get_sign(operand_smaller)
    larger_operand_sign = self._float_utils.get_sign(operand_larger)
    smaller_operand_exponent = self._float_utils.get_exponent(operand_smaller)
    larger_operand_exponent = self._float_utils.get_exponent(operand_larger)
    smaller_operand_mantissa = pyrtl.concat(pyrtl.Const(1), self._float_utils.get_mantissa(operand_smaller))
    larger_operand_mantissa = pyrtl.concat(pyrtl.Const(1), self._float_utils.get_mantissa(operand_larger))

    exponent_diff = larger_operand_exponent - smaller_operand_exponent
    smaller_mantissa_shifted = pyrtl.shift_right_logical(smaller_operand_mantissa, exponent_diff)
    grs = pyrtl.WireVector(bitwidth=3) # guard, round, sticky bits for rounding
    with pyrtl.conditional_assignment:
      with exponent_diff >= 2:
        guard_and_round = pyrtl.shift_right_logical(smaller_operand_mantissa, exponent_diff - 2)[:2]
        mask = pyrtl.shift_left_logical(pyrtl.Const(1, bitwidth=self._num_mant_bits), exponent_diff - 2) - 1
        sticky = (smaller_operand_mantissa & mask) != 0
        grs |= pyrtl.concat(guard_and_round, sticky)
      with exponent_diff == 1:
        grs |= pyrtl.concat(smaller_operand_mantissa[0], pyrtl.Const(0, bitwidth=2))
      with pyrtl.otherwise:
        grs |= 0
    smaller_mantissa_shifted_grs = pyrtl.concat(smaller_mantissa_shifted, grs)
    larger_mantissa_extended = pyrtl.concat(larger_operand_mantissa, pyrtl.Const(0, bitwidth=3))

    sum_exponent, sum_mantissa, sum_grs, sum_carry = self._add_operands(
      larger_operand_exponent,
      smaller_mantissa_shifted_grs,
      larger_mantissa_extended
    )

    sub_exponent, sub_mantissa, sub_grs, num_leading_zeros = self._sub_operands(
      larger_operand_exponent,
      smaller_mantissa_shifted_grs,
      larger_mantissa_extended
    )

    # WireVectors for the raw addition or subtraction result, before handling
    # special cases
    raw_result_exponent = pyrtl.WireVector(bitwidth=self._num_exp_bits)
    raw_result_mantissa = pyrtl.WireVector(bitwidth=self._num_mant_bits)
    if self._rounding_mode == RoundingMode.ROUND_TO_NEAREST_TIES_TO_EVEN:
      raw_result_grs = pyrtl.WireVector(bitwidth=3)

    with pyrtl.conditional_assignment:
      with smaller_operand_sign == larger_operand_sign: # add
        raw_result_exponent |= sum_exponent
        raw_result_mantissa |= sum_mantissa
        if self._rounding_mode == RoundingMode.ROUND_TO_NEAREST_TIES_TO_EVEN:
          raw_result_grs |= sum_grs
      with pyrtl.otherwise: # sub
        raw_result_exponent |= sub_exponent
        raw_result_mantissa |= sub_mantissa
        if self._rounding_mode == RoundingMode.ROUND_TO_NEAREST_TIES_TO_EVEN:
          raw_result_grs |= sub_grs
    
    if self._rounding_mode == RoundingMode.ROUND_TO_NEAREST_TIES_TO_EVEN:
      raw_result_rounded_exponent, raw_result_rounded_mantissa, rounding_exponent_incremented = self._round(
          raw_result_exponent,
          raw_result_mantissa,
          raw_result_grs
      )

    smaller_operand_nan = self._float_utils.is_NaN(operand_smaller)
    larger_operand_nan = self._float_utils.is_NaN(operand_larger)
    smaller_operand_inf = self._float_utils.is_inf(operand_smaller)
    larger_operand_inf = self._float_utils.is_inf(operand_larger)
    smaller_operand_zero = self._float_utils.is_zero(operand_smaller)
    larger_operand_zero = self._float_utils.is_zero(operand_larger)

    # WireVectors for the final result after handling special cases
    final_result_sign = pyrtl.WireVector(bitwidth=1)
    final_result_mantissa = pyrtl.WireVector(bitwidth=self._num_mant_bits)
    final_result_exponent = pyrtl.WireVector(bitwidth=self._num_exp_bits)

    # handle special cases
    with pyrtl.conditional_assignment:
      # if either operand is NaN or both operands are infinity of opposite signs, the result is NaN
      with smaller_operand_nan | larger_operand_nan | (smaller_operand_inf & larger_operand_inf & (larger_operand_sign != smaller_operand_sign)):
        final_result_sign |= larger_operand_sign
        self._float_utils.make_output_NaN(final_result_exponent, final_result_mantissa)
      # infinities
      with smaller_operand_inf:
        final_result_sign |= larger_operand_sign
        self._float_utils.make_output_inf(final_result_exponent, final_result_mantissa)
      with larger_operand_inf:
        final_result_sign |= larger_operand_sign
        self._float_utils.make_output_inf(final_result_exponent, final_result_mantissa)
      # +num + -num = +0
      with (smaller_operand_mantissa == larger_operand_mantissa) & (smaller_operand_exponent == larger_operand_exponent) & (larger_operand_sign != smaller_operand_sign):
        final_result_sign |= 0
        self._float_utils.make_output_zero(final_result_exponent, final_result_mantissa)
      with smaller_operand_zero:
        final_result_sign |= larger_operand_sign
        final_result_mantissa |= larger_operand_mantissa
        final_result_exponent |= larger_operand_exponent
      with larger_operand_zero:
        final_result_sign |= smaller_operand_sign
        final_result_mantissa |= smaller_operand_mantissa
        final_result_exponent |= smaller_operand_exponent
      # overflow and underflow
      initial_larger_exponent_max_value = pyrtl.Const(2**self._num_exp_bits - 2)
      if self._rounding_mode == RoundingMode.ROUND_TO_NEAREST_TIES_TO_EVEN:
        larger_exponent_max_value = initial_larger_exponent_max_value - sum_carry - rounding_exponent_incremented
      else:
        larger_exponent_max_value = initial_larger_exponent_max_value - sum_carry
      initial_larger_exponent_min_value = pyrtl.Const(1)
      if self._rounding_mode == RoundingMode.ROUND_TO_NEAREST_TIES_TO_EVEN:
        larger_exponent_min_value = initial_larger_exponent_min_value + num_leading_zeros - rounding_exponent_incremented
      else:
        larger_exponent_min_value = initial_larger_exponent_min_value + num_leading_zeros
      with (smaller_operand_sign == larger_operand_sign) & (larger_operand_exponent > larger_exponent_max_value): # detect overflow on addition
        final_result_sign |= larger_operand_sign
        if self._rounding_mode == RoundingMode.ROUND_TO_NEAREST_TIES_TO_EVEN:
          self._float_utils.make_output_inf(final_result_exponent, final_result_mantissa)
        else:
          self._float_utils.make_output_largest_finite_number(final_result_exponent, final_result_mantissa)
      with (smaller_operand_sign != larger_operand_sign) & (larger_operand_exponent < larger_exponent_min_value): # detect underflow on subtraction
        final_result_sign |= larger_operand_sign
        self._float_utils.make_output_zero(final_result_exponent, final_result_mantissa)
      with pyrtl.otherwise:
        final_result_sign |= larger_operand_sign
        if self._rounding_mode == RoundingMode.ROUND_TO_NEAREST_TIES_TO_EVEN:
          final_result_exponent |= raw_result_rounded_exponent
          final_result_mantissa |= raw_result_rounded_mantissa
        else:
          final_result_exponent |= raw_result_exponent
          final_result_mantissa |= raw_result_mantissa

    return pyrtl.concat(final_result_sign, final_result_exponent, final_result_mantissa)
  
  def sub(
      self,
      operand_a: pyrtl.WireVector,
      operand_b: pyrtl.WireVector
  ) -> pyrtl.WireVector:
    operand_b_negated = operand_b ^ pyrtl.concat(pyrtl.Const(1, bitwidth=1), pyrtl.Const(0, bitwidth=self._num_exp_bits + self._num_mant_bits))
    return self.add(operand_a, operand_b_negated)
  
  def _add_operands(
      self,
      larger_operand_exponent: pyrtl.WireVector,
      smaller_mantissa_shifted_grs: pyrtl.WireVector,
      larger_mantissa_extended: pyrtl.WireVector
  ) -> tuple[pyrtl.WireVector, pyrtl.WireVector, pyrtl.WireVector, pyrtl.WireVector]:
    sum_mantissa_grs = pyrtl.WireVector()
    sum_mantissa_grs <<= larger_mantissa_extended + smaller_mantissa_shifted_grs
    sum_carry = sum_mantissa_grs[-1]
    sum_mantissa = pyrtl.select(sum_carry, sum_mantissa_grs[4:], sum_mantissa_grs[3:-1])
    sum_grs = pyrtl.select(sum_carry,
                            pyrtl.concat(sum_mantissa_grs[2:4], sum_mantissa_grs[:2] != 0),
                            sum_mantissa_grs[:3])
    sum_exponent = pyrtl.select(sum_carry, larger_operand_exponent + 1, larger_operand_exponent)
    return sum_exponent, sum_mantissa, sum_grs, sum_carry
  
  def _sub_operands(
      self,
      larger_operand_exponent: pyrtl.WireVector,
      smaller_mantissa_shifted_grs: pyrtl.WireVector,
      larger_mantissa_extended: pyrtl.WireVector
  ) -> tuple[pyrtl.WireVector, pyrtl.WireVector, pyrtl.WireVector, pyrtl.WireVector]:
    def leading_zero_priority_encoder(
        wire: pyrtl.WireVector,
        length: int
    ):
      out = pyrtl.WireVector(bitwidth=pyrtl.infer_val_and_bitwidth(length-1).bitwidth)
      with pyrtl.conditional_assignment:
        for i in range(wire.bitwidth - 1, wire.bitwidth - length - 1, -1):
          with wire[i]:
            out |= wire.bitwidth - i - 1
      return out

    sub_mantissa_grs = pyrtl.WireVector(bitwidth=self._num_mant_bits + 4)
    sub_mantissa_grs <<= larger_mantissa_extended - smaller_mantissa_shifted_grs
    num_leading_zeros = leading_zero_priority_encoder(sub_mantissa_grs, self._num_mant_bits + 1)
    sub_mantissa_grs_shifted = pyrtl.shift_left_logical(sub_mantissa_grs, num_leading_zeros)
    sub_mantissa = sub_mantissa_grs_shifted[3:]
    sub_grs = sub_mantissa_grs_shifted[:3]
    sub_exponent = larger_operand_exponent - num_leading_zeros
    return sub_exponent, sub_mantissa, sub_grs, num_leading_zeros
  
  def _round(self,
      raw_result_exponent: pyrtl.WireVector,
      raw_result_mantissa: pyrtl.WireVector,
      raw_result_grs: pyrtl.WireVector
  ) -> tuple[pyrtl.WireVector, pyrtl.WireVector]:
    last = raw_result_mantissa[0]
    guard = raw_result_grs[2]
    round = raw_result_grs[1]
    sticky = raw_result_grs[0]
    round_up = guard & (last | round | sticky)
    raw_result_rounded_mantissa = pyrtl.WireVector(bitwidth=self._num_mant_bits)
    raw_result_rounded_exponent = pyrtl.WireVector(bitwidth=self._num_exp_bits)
    rounding_exponent_incremented = pyrtl.WireVector(bitwidth=1)
    with pyrtl.conditional_assignment:
      with round_up:
        with raw_result_mantissa == (1 << self._num_mant_bits) - 1:
          raw_result_rounded_mantissa |= 0
          raw_result_rounded_exponent |= raw_result_exponent + 1
          rounding_exponent_incremented |= 1
        with pyrtl.otherwise:
          raw_result_rounded_mantissa |= raw_result_mantissa + 1
          raw_result_rounded_exponent |= raw_result_exponent
          rounding_exponent_incremented |= 0
      with pyrtl.otherwise:
        raw_result_rounded_mantissa |= raw_result_mantissa
        raw_result_rounded_exponent |= raw_result_exponent
        rounding_exponent_incremented |= 0
    return raw_result_rounded_exponent, raw_result_rounded_mantissa, rounding_exponent_incremented