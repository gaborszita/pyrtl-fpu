import unittest
import pyrtl
from pyrtlfloat import PyrtlFloat, RoundingMode, FloatingPointType
import softfloat_test_generator as stg
from tqdm import tqdm

class TestPyrtlFloat(unittest.TestCase):
  NUM_RANDOM_TESTS = 500000
  FLOAT_TYPES = (
    (FloatingPointType.FLOAT16, stg.FloatingPointType.FLOAT16),
    (FloatingPointType.FLOAT32, stg.FloatingPointType.FLOAT32),
    (FloatingPointType.FLOAT64, stg.FloatingPointType.FLOAT64),
  )
  ROUNDING_MODES = {
    (RoundingMode.ROUND_TO_NEAREST_TIES_TO_EVEN, stg.RoundingMode.RNE),
    (RoundingMode.TRUNCATE, stg.RoundingMode.RTZ),
  }

  def is_nan_bits(self, value: int, fp_type: FloatingPointType) -> bool:
    props = fp_type.value
    exponent_mask = (1 << props.num_exponent_bits) - 1
    mantissa_mask = (1 << props.num_mantissa_bits) - 1
    exponent = (value >> props.num_mantissa_bits) & exponent_mask
    mantissa = value & mantissa_mask
    return exponent == exponent_mask and mantissa != 0

  def get_float_bitwidth(self, fp_type: FloatingPointType) -> int:
    props = fp_type.value
    return 1 + props.num_exponent_bits + props.num_mantissa_bits

  def _run_binary_op(self, op_name: str, generator):
    for pyrtl_type, stg_type in self.FLOAT_TYPES:
      bitwidth = self.get_float_bitwidth(pyrtl_type)
      for pyrtl_round, stg_round in self.ROUNDING_MODES:
        with self.subTest(op=op_name, fp_type=pyrtl_type.name, rounding=pyrtl_round.name):
          pyrtl.reset_working_block()
          operand_a = pyrtl.Input(bitwidth=bitwidth, name='operand_a')
          operand_b = pyrtl.Input(bitwidth=bitwidth, name='operand_b')
          result = pyrtl.Output(bitwidth=bitwidth, name='result')
          fpu = PyrtlFloat(pyrtl_type, pyrtl_round)
          result <<= getattr(fpu, op_name)(operand_a, operand_b)

          sim = pyrtl.FastSimulation()
          stg.reset_rng()

          progress_bar_description = f'{pyrtl_type.name} {op_name.upper()} {pyrtl_round.name}'
          for _ in tqdm(range(self.NUM_RANDOM_TESTS), desc=progress_bar_description, leave=False):
            operand_a_bits, operand_b_bits, expected_bits = generator(stg_type, stg_round)

            sim.step({
              'operand_a': operand_a_bits,
              'operand_b': operand_b_bits,
            })

            actual = sim.inspect('result')
            expected = expected_bits

            # NaN has multiple representations, so an equality check may fail 
            # for a valid NaN result that just has a different representation. 
            # Therefore, we simply check if both values are NaN.
            if self.is_nan_bits(expected, pyrtl_type):
              self.assertTrue(self.is_nan_bits(actual, pyrtl_type))
            else:
              self.assertEqual(actual, expected)
              

  def test_multiply_matches_softfloat(self):
    self._run_binary_op('multiply', stg.generate_mul_test_case)

  def test_add_matches_softfloat(self):
    self._run_binary_op('add', stg.generate_add_test_case)

  def test_sub_matches_softfloat(self):
    self._run_binary_op('sub', stg.generate_sub_test_case)


if __name__ == "__main__":
  unittest.main()