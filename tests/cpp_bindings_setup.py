from setuptools import setup, Extension
import pybind11

ext_modules = [
    Extension(
        "fmult",  # This will be the Python module name
        ["multiply_floats.cpp"],
        include_dirs=[pybind11.get_include()],
        language='c++',
        extra_compile_args=['-O3', '-std=c++23'],
    ),
]

setup(
    name="fmult",
    ext_modules=ext_modules,
)
