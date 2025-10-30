from .floatwirevector import FloatWireVector
from .pyrtlfloat import PyrtlFloat
from ._types import *
import pyrtl

# setting default rounding mode
PyrtlFloat.set_default_mode(FloatingPointType.FLOAT32, RoundingMode.ROUND_TO_NEAREST_TIES_TO_EVEN)

a = pyrtl.Input(bitwidth=32, name='a')
b = pyrtl.Input(bitwidth=32, name='b')
out = pyrtl.Output(bitwidth=32, name='out')

# FloatWireVector is a WireVector wrapper and arithmetic operators on it
# trigger floating point operations instead of integer operations
a_float = FloatWireVector()
b_float = FloatWireVector()
c_float = FloatWireVector()
d_float = FloatWireVector()

a_float.pyrtl_wv <<= a
b_float.pyrtl_wv <<= b

# do some floating point operations - here, we compute (a + b) - a = a
c_float <<= a_float + b_float
d_float <<= c_float - a_float

# we get the wrapped WireVector from the d_float to connect it to out
out <<= d_float.pyrtl_wv

sim = pyrtl.Simulation()
a_test_val = 0b00010000000010000000000001100000
b_test_val = 0b00010000000010000000000000000110
sim.step({'a': a_test_val, 'b': b_test_val})

print(bin(sim.inspect('out')))

if sim.inspect('out') == b_test_val:
  print("success!")