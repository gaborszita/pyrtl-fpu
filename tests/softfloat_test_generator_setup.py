from setuptools import setup
from pybind11.setup_helpers import Pybind11Extension, build_ext

class BuildExt(build_ext):
  def build_extensions(self):
    for ext in self.extensions:
      ext.extra_compile_args = ['-std=c++17',
        '-Iberkeley-softfloat-3/source/include']
      ext.extra_link_args = ['berkeley-softfloat-3/build/Linux-386-GCC/softfloat.a']
    build_ext.build_extensions(self)

ext_modules = [
    Pybind11Extension(
        "softfloat_test_generator",
        ["softfloat_test_generator.cpp"]
    ),
]

setup(name="softfloat_test_generator", ext_modules=ext_modules, cmdclass={"build_ext": BuildExt})