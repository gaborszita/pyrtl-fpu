import unittest
import pyrtl
from pyrtlfloat import PyrtlFloat, RoundingMode, FloatingPointType
from .utils import FloatBuilder

class TestMultiply(unittest.TestCase):
  def setUp(self):
    self.pyrtl_float_round_to_nearest = PyrtlFloat(
      FloatingPointType.FLOAT32, RoundingMode.ROUND_TO_NEAREST_TIES_TO_EVEN)
    self.pyrtl_float_truncate = PyrtlFloat(
      FloatingPointType.FLOAT32, RoundingMode.TRUNCATE)
    self.float_builder = FloatBuilder(FloatingPointType.FLOAT32)
    pyrtl.reset_working_block()
    operand_a = pyrtl.Input(bitwidth=32, name='operand_a')
    operand_b = pyrtl.Input(bitwidth=32, name='operand_b')
    #self.result_round_to_nearest = pyrtl.Output(bitwidth=32, name='result_round_to_nearest')
    self.result_truncate = pyrtl.Output(bitwidth=32, name='result_truncate')
    #self.result_round_to_nearest <<= self.pyrtl_float_round_to_nearest.add(operand_a, operand_b)
    self.result_truncate <<= self.pyrtl_float_truncate.add(operand_a, operand_b)
    self.sim = pyrtl.FastSimulation()

  def test_multiply_simple(self):
    return
    operand_a = self.float_builder.build(0, 127, 0)
    operand_b = self.float_builder.build(0, 127, 0)
    self.sim.step({'operand_a': operand_a, 'operand_b': operand_b})
    res = self.sim.inspect('result_round_to_nearest')
    sign, exponent, mantissa = self.float_builder.decompose(res)
    self.assertEqual(sign, 0)
    self.assertEqual(exponent, 127)
    self.assertEqual(mantissa, 0)
    res = self.sim.inspect('result_truncate')
    sign, exponent, mantissa = self.float_builder.decompose(res)
    self.assertEqual(sign, 0)
    self.assertEqual(exponent, 127)
    self.assertEqual(mantissa, 0)


  def test_multiply_csv_file(self):
    return
    with open('tests/multiply_test_cases.csv', 'r') as f:
      header = f.readline()  # Skip the header line
      total_cases = sum(1 for _ in f)
      f.seek(0)  # Reset file pointer to the beginning
      f.readline()  # Skip the header line again

      for idx, line in enumerate(f, 1):
        a_str, b_str, expected_str = line.strip().split(',')[:3]
        operand_a = int(a_str)
        operand_b = int(b_str)
        expected = int(expected_str)
        self.sim.step({'operand_a': operand_a, 'operand_b': operand_b})
        res = self.sim.inspect('result_truncate')

        def is_nan_bits(x):
            exponent = (x >> 23) & 0xFF
            mantissa = x & 0x7FFFFF
            return exponent == 0xFF and mantissa != 0
            
        if is_nan_bits(expected):
          self.assertTrue(is_nan_bits(res), f"Expected NaN, but got {res} for inputs {a_str}, {b_str}")
        else:
          self.assertEqual(res, expected, f'Failed for inputs {a_str}, {b_str} with rounding mode ROUND_TO_NEAREST_TIES_TO_EVEN')
            
        if idx % 100 == 0 or idx == total_cases:
          print(f"Progress: {idx}/{total_cases} test cases completed")
        #res = self.sim.inspect('result_truncate')
        #self.assertEqual(res, expected, f'Failed for inputs {a_str}, {b_str} with rounding mode TRUNCATE')
        
  def test_add_csv_file(self):
    #return
    with open('tests/multiply_test_cases.csv', 'r') as f:
      header = f.readline()  # Skip the header line
      total_cases = sum(1 for _ in f)
      f.seek(0)  # Reset file pointer to the beginning
      f.readline()  # Skip the header line again

      for idx, line in enumerate(f, 1):
        line_splitted = line.strip().split(',')
        a_str, b_str, expected_str = [line_splitted[0], line_splitted[1], line_splitted[3]]
        operand_a = int(a_str)
        operand_b = int(b_str)
        expected = int(expected_str)
        self.sim.step({'operand_a': operand_a, 'operand_b': operand_b})
        res = self.sim.inspect('result_truncate')

        def is_nan_bits(x):
            exponent = (x >> 23) & 0xFF
            mantissa = x & 0x7FFFFF
            return exponent == 0xFF and mantissa != 0
            
        if is_nan_bits(expected):
          self.assertTrue(is_nan_bits(res), f"Expected NaN, but got {res} for inputs {a_str}, {b_str}")
        else:
          self.assertEqual(res, expected, f'Failed for inputs {a_str}, {b_str} with rounding mode ROUND_TO_NEAREST_TIES_TO_EVEN')
            
        if idx % 100 == 0 or idx == total_cases:
          print(f"Progress: {idx}/{total_cases} test cases completed")
        #res = self.sim.inspect('result_truncate')
        #self.assertEqual(res, expected, f'Failed for inputs {a_str}, {b_str} with rounding mode TRUNCATE')

if __name__ == "__main__":
  unittest.main()