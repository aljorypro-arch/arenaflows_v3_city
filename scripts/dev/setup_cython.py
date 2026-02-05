
from setuptools import setup
from Cython.Build import cythonize
import numpy

setup(
    name='ReplayFastCore',
    ext_modules=cythonize("src/agents/replay_fast_core.pyx"),
    include_dirs=[numpy.get_include()]
)
