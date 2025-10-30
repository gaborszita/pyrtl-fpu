import pyrtl
from ._types import FPTypeProperties, RoundingMode
from ._float_utills import FloatUtils

class MultiplicationHelper:
  def __init__(self, rounding_mode: RoundingMode, fp_type_props: FPTypeProperties, float_utils: FloatUtils):
    self._rounding_mode = rounding_mode
    self._num_exp_bits = fp_type_props.num_exponent_bits
    self._num_mant_bits = fp_type_props.num_mantissa_bits
    self._float_utils = float_utils
    self._exponent_bias = 2**(self._num_exp_bits-1) - 1

  def multiply(
      self,
      operand_a: pyrtl.WireVector,
      operand_b: pyrtl.WireVector
  ) -> pyrtl.WireVector:
    operand_a_daz = self._float_utils.make_denormals_zero(operand_a)
    operand_b_daz = self._float_utils.make_denormals_zero(operand_b)
    a_sign = self._float_utils.get_sign(operand_a_daz)
    b_sign = self._float_utils.get_sign(operand_b_daz)
    a_exponent = self._float_utils.get_exponent(operand_a_daz)
    b_exponent = self._float_utils.get_exponent(operand_b_daz)

    result_sign = a_sign ^ b_sign
    operand_exponent_sums = a_exponent + b_exponent
    product_exponent = operand_exponent_sums - pyrtl.Const(self._exponent_bias)

    a_mantissa = pyrtl.concat(pyrtl.Const(1), self._float_utils.get_mantissa(operand_a_daz))
    b_mantissa = pyrtl.concat(pyrtl.Const(1), self._float_utils.get_mantissa(operand_b_daz))
    product_mantissa = a_mantissa * b_mantissa

    normalized_product_exponent = pyrtl.WireVector(bitwidth=self._num_exp_bits+1)
    normalized_product_mantissa = pyrtl.WireVector(bitwidth=self._num_mant_bits)

    need_to_normalize = product_mantissa[-1]

    if self._rounding_mode == RoundingMode.ROUND_TO_NEAREST_TIES_TO_EVEN:
      guard = pyrtl.WireVector(bitwidth=1)
      sticky = pyrtl.WireVector(bitwidth=1)
      last = pyrtl.WireVector(bitwidth=1)

    with pyrtl.conditional_assignment:
      with need_to_normalize:
        normalized_product_mantissa |= product_mantissa[-self._num_mant_bits-1:]
        normalized_product_exponent |= product_exponent + 1
        if self._rounding_mode == RoundingMode.ROUND_TO_NEAREST_TIES_TO_EVEN:
          guard |= product_mantissa[-self._num_mant_bits-2]
          sticky |= product_mantissa[:-self._num_mant_bits-2] != 0
          last |= product_mantissa[-self._num_mant_bits-1]
      with pyrtl.otherwise:
        normalized_product_mantissa |= product_mantissa[-self._num_mant_bits-2:-1]
        normalized_product_exponent |= product_exponent
        if self._rounding_mode == RoundingMode.ROUND_TO_NEAREST_TIES_TO_EVEN:
          guard |= product_mantissa[-self._num_mant_bits-3]
          sticky |= product_mantissa[:-self._num_mant_bits-3] != 0
          last |= product_mantissa[-self._num_mant_bits-2]

    if self._rounding_mode == RoundingMode.ROUND_TO_NEAREST_TIES_TO_EVEN:
      rounded_product_mantissa = pyrtl.WireVector(bitwidth=self._num_mant_bits)
      rounded_product_exponent = pyrtl.WireVector(bitwidth=self._num_exp_bits+1)
      exponent_incremented = pyrtl.WireVector(bitwidth=1)
      with pyrtl.conditional_assignment:
        with guard & (last | sticky):
          with normalized_product_mantissa == (1 << self._num_mant_bits) - 1:
            rounded_product_mantissa |= 0
            rounded_product_exponent |= normalized_product_exponent + 1
            exponent_incremented |= 1
          with pyrtl.otherwise:
            rounded_product_mantissa |= normalized_product_mantissa + 1
            rounded_product_exponent |= normalized_product_exponent
            exponent_incremented |= 0
        with pyrtl.otherwise:
          rounded_product_mantissa |= normalized_product_mantissa
          rounded_product_exponent |= normalized_product_exponent
          exponent_incremented |= 0

    result_exponent = pyrtl.WireVector(bitwidth=self._num_exp_bits)
    result_mantissa = pyrtl.WireVector(bitwidth=self._num_mant_bits)

    operand_a_nan = self._float_utils.is_NaN(operand_a_daz)
    operand_b_nan = self._float_utils.is_NaN(operand_b_daz)
    operand_a_inf = self._float_utils.is_inf(operand_a_daz)
    operand_b_inf = self._float_utils.is_inf(operand_b_daz)
    operand_a_zero = self._float_utils.is_zero(operand_a_daz)
    operand_b_zero = self._float_utils.is_zero(operand_b_daz)
    operand_a_denormalized = self._float_utils.is_denormalized(operand_a_daz)
    operand_b_denormalized = self._float_utils.is_denormalized(operand_b_daz)

    # Overflow and underflow checks (only for normal cases)
    sum_exponent_max_value = pyrtl.Const(2**self._num_exp_bits - 2 + self._exponent_bias)
    sum_exponent_min_value = pyrtl.Const(1 + self._exponent_bias)
    if self._rounding_mode == RoundingMode.ROUND_TO_NEAREST_TIES_TO_EVEN:
      exponent_max_value = sum_exponent_max_value - need_to_normalize - exponent_incremented
      exponent_min_value = sum_exponent_min_value - need_to_normalize - exponent_incremented
    else:
      exponent_max_value = sum_exponent_max_value - need_to_normalize
      exponent_min_value = sum_exponent_min_value - need_to_normalize

    if self._rounding_mode == RoundingMode.ROUND_TO_NEAREST_TIES_TO_EVEN:
      raw_result_exponent = rounded_product_exponent[0:self._num_exp_bits]
      raw_result_mantissa = rounded_product_mantissa
    else:
      raw_result_exponent = normalized_product_exponent[0:self._num_exp_bits]
      raw_result_mantissa = normalized_product_mantissa
    
    with pyrtl.conditional_assignment:
      # nan
      with operand_a_nan | operand_b_nan | (operand_a_inf & operand_b_zero) | (operand_a_zero & operand_b_inf):
        self._float_utils.make_output_NaN(result_exponent, result_mantissa)
      # infinity
      with operand_a_inf | operand_b_inf:
        self._float_utils.make_output_inf(result_exponent, result_mantissa)
      # overflow
      with operand_exponent_sums > exponent_max_value:
        if self._rounding_mode == RoundingMode.ROUND_TO_NEAREST_TIES_TO_EVEN:
          self._float_utils.make_output_inf(result_exponent, result_mantissa)
        else:
          self._float_utils.make_output_largest_finite_number(result_exponent, result_mantissa)
      # zero or underflow
      with operand_a_zero | operand_b_zero | (operand_exponent_sums < exponent_min_value) | operand_a_denormalized | operand_b_denormalized:
        self._float_utils.make_output_zero(result_exponent, result_mantissa)
      with pyrtl.otherwise:
        result_exponent |= raw_result_exponent
        result_mantissa |= raw_result_mantissa

    return pyrtl.concat(result_sign, result_exponent, result_mantissa)