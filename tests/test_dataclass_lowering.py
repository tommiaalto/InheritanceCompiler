import sys
import unittest
from pathlib import Path

import numpy as np


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

from InheritanceCompiler import transpile_code


class DataclassLoweringTests(unittest.TestCase):
    def test_default_and_post_init(self):
        source = '''
from dataclasses import dataclass

@dataclass
class Measurement:
    value: float
    scale: float = 2.0

    def __post_init__(self):
        self.value = self.value * self.scale

    def scaled_value(self) -> float:
        return self.value
'''
        _, jit_code = transpile_code(source)
        namespace = {'__name__': 'dataclass_default_test'}
        exec(jit_code, namespace)

        measurement = namespace['Measurement'](value=3.0)

        self.assertEqual(
            measurement.scaled_value(namespace['__registry']), 6.0
        )

    def test_frozen_dataclass_with_array_field(self):
        source = '''
from dataclasses import dataclass
from numba import types

@dataclass(frozen=True)
class ArrayHolder:
    values: types.float64[:]

    def sum_values(self) -> float:
        total = 0.0
        for value in self.values:
            total += value
        return total
'''
        _, jit_code = transpile_code(source)
        namespace = {'__name__': 'dataclass_array_test'}
        exec(jit_code, namespace)

        holder = namespace['ArrayHolder'](
            values=np.array([1.0, 2.0, 3.0])
        )

        self.assertEqual(holder.sum_values(namespace['__registry']), 6.0)

    def test_field_default(self):
        source = '''
from dataclasses import dataclass, field

@dataclass
class Item:
    count: int = field(default=3)

    def get_count(self) -> int:
        return self.count
'''
        _, jit_code = transpile_code(source)
        namespace = {'__name__': 'dataclass_field_default_test'}
        exec(jit_code, namespace)

        item = namespace['Item']()

        self.assertEqual(item.get_count(namespace['__registry']), 3)

    def test_post_double_init_alias(self):
        source = '''
from dataclasses import dataclass

@dataclass
class AliasMeasurement:
    value: float

    def __post__init__(self):
        self.value += 1.0

    def get_value(self) -> float:
        return self.value
'''
        _, jit_code = transpile_code(source)
        namespace = {'__name__': 'dataclass_post_alias_test'}
        exec(jit_code, namespace)

        measurement = namespace['AliasMeasurement'](value=2.0)

        self.assertEqual(measurement.get_value(namespace['__registry']), 3.0)


if __name__ == '__main__':
    unittest.main()
