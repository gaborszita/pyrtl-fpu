import pyrtl
from enum import Enum
from dataclasses import dataclass
from ._multiplication import MultiplicationHelper
from ._add_sub import AddSubHelper
from ._types import RoundingMode, FloatingPointType
from ._float_utills import FloatUtils

class PyrtlFloat:
  def __init__(self, floating_point_type: FloatingPointType, rounding_mode: RoundingMode):
    float_utils = FloatUtils(floating_point_type.value)
    self._multiplication_helper = MultiplicationHelper(rounding_mode, floating_point_type.value, float_utils)
    self._add_sub_helper = AddSubHelper(rounding_mode, floating_point_type.value, float_utils)

  def multiply(
      self,
      operand_a: pyrtl.WireVector,
      operand_b: pyrtl.WireVector
  ) -> pyrtl.WireVector:
    return self._multiplication_helper.multiply(operand_a, operand_b)

  def add(
      self,
      operand_a: pyrtl.WireVector,
      operand_b: pyrtl.WireVector
  ) -> pyrtl.WireVector:
    return self._add_sub_helper.add(operand_a, operand_b)

  def sub(
      self,
      operand_a: pyrtl.WireVector,
      operand_b: pyrtl.WireVector
  ) -> pyrtl.WireVector:
    return self._add_sub_helper.sub(operand_a, operand_b)

  @staticmethod
  def set_default_mode(floating_point_type: FloatingPointType, rounding_mode: RoundingMode):
    PyrtlFloat.default_fpu = PyrtlFloat(floating_point_type, rounding_mode)


if __name__ == "__main__":
  operand_a = pyrtl.Input(bitwidth=16, name='a')
  operand_b = pyrtl.Input(bitwidth=16, name='b')
  result = pyrtl.Output(bitwidth=16, name='result')

  fpu = PyrtlFloat(FloatingPointType.FLOAT16, RoundingMode.TRUNCATE)

  result <<= fpu.add(operand_a, operand_b)


  def float16_to_float(num):
    sign = (num >> 15) & 1
    exponent = (num >> 10) & 0x1F
    mantissa = num & 0x3FF
    if exponent == 0:
      return (-1)**sign * (mantissa / (2**10)) * 2**(-14)
    elif exponent == 0x1F:  # Handle NaN or infinity
      return float('inf') if mantissa == 0 else float('nan')
    else:
      return (-1)**sign * (1 + mantissa / (2**10)) * 2**(exponent - 15)

  #a_val = 2448394087
  #b_val = 302434989

  a_val = 0b1011100001000010
  b_val = 0b0011100001000010

  print('a', f'{a_val:0{16}b}')
  print('b', f'{b_val:0{16}b}')

  print("a", float16_to_float(a_val))
  print("b", float16_to_float(b_val))
  print("result", float16_to_float(a_val) + float16_to_float(b_val))

  sim = pyrtl.Simulation()
  sim.step({'a': a_val, 'b': b_val})
  print('computed result', f'{sim.inspect('result'):0{16}b}')
  #expected = 275804056
  actual = 0b1011100000000000
  expected = 0
  print('actual result  ', f'{actual:0{16}b}')
  print('expected result', f'{expected:0{16}b}')

  print('computed mantisssa', f'{sim.inspect('result') & 0x7FFFFF:0{7}b}')
  print('expected mantisssa', f'{expected & 0x7FFFFF:0{7}b}')

  #print("pre_mant", f'{sim.inspect("pre_mant"):0{23}b}')

  #print("smaller_mantissa_shifted_grs", bin(sim.inspect('smaller_mantissa_shifted_grs')))
  #print("larger_mantissa_extended.   ", bin(sim.inspect('larger_mantissa_extended')))
  #print("sub_mantissa_grs.           ", bin(sim.inspect('sub_mantissa_grs')))
  #print("sum_mantissa_grs.           ", bin(sim.inspect('sum_mantissa_grs')))

  #print("operand_a_daz", bin(sim.inspect('operand_a_daz')))
  #print("operand_b_daz", bin(sim.inspect('operand_b_daz')))

  #print("exp min: ", sim.inspect('exp_min'))
  #print("exp val: ", sim.inspect('exp_val'))

  result = sim.inspect('result')

  print('floating point proc calculated float32: ', float16_to_float(result))

  print(float16_to_float(result - 1))
  print(float16_to_float(result))
  print(float16_to_float(result + 1))

  print(bin(result))
  #print("guard: ", sim.inspect('guard'))
  #print("round: ", sim.inspect('round'))
  #print("sticky: ", sim.inspect('sticky'))


#            111111110011001001001100000
#a: 010010100 11111110011001001001100
#b: 010001101 01001000100011010000111
#            10100100010001101001
#exponent diff: 7

#111111110011001001001100000
#000000010100100010001101001

#computed by me:
#1000000000111101011011001001
#pyrtl computed:
#1000000000111101011011001001

# base mantissa: 23
# implicit 1: 24
# grs: 27
# adding overflow: 28

# 111111110 11110100001011101010101
# 111111110 01111110100010110000010