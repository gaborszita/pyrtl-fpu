from __future__ import annotations
from ._types import PyrtlFloatException
import pyrtl
from .pyrtlfloat import PyrtlFloat

class FloatWireVector:
  def __init__(self):
    self.pyrtl_wv = pyrtl.WireVector()
  
  def __ilshift__(self, other: FloatWireVector):
    if isinstance(other, pyrtl.WireVector):
      raise PyrtlFloatException("You cannot drive a FloatWireVector using a PyRTL " \
      "WireVector with the <<= operator. Instead, you can access the internal " \
      "PyRTL WireVector through the pyrtl_wv attribute and drive that directly.")
    if not isinstance(other, FloatWireVector):
      raise PyrtlFloatException("FloatWireVector can only be driven by another FloatWireVector.")

    self.pyrtl_wv <<= other.pyrtl_wv
    return self
  
  def __add__(self, other: FloatWireVector):
    self._ensure_default_fpu_set()
    ret = FloatWireVector()
    ret.pyrtl_wv <<= PyrtlFloat.default_fpu.add(self.pyrtl_wv, other.pyrtl_wv)
    return ret
  
  def __sub__(self, other: FloatWireVector):
    self._ensure_default_fpu_set()
    ret = FloatWireVector()
    ret.pyrtl_wv <<= PyrtlFloat.default_fpu.sub(self.pyrtl_wv, other.pyrtl_wv)
    return ret
  
  def __mul__(self, other: FloatWireVector):
    self._ensure_default_fpu_set()
    ret = FloatWireVector()
    ret.pyrtl_wv <<= PyrtlFloat.default_fpu.multiply(self.pyrtl_wv, other.pyrtl_wv)
    return ret
  
  def _ensure_default_fpu_set(self):
    if not hasattr(PyrtlFloat, "default_fpu"):
      raise PyrtlFloatException("You must set the default floating point and rounding mode " \
                                "using PyrtlFloat.set_default_mode before using arithmetic " \
                                "operations on FloatWireVector!")