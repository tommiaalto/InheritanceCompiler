"""Tests for lowering integer Enum and IntEnum members to module constants."""

import importlib.util
import os
import sys
import tempfile
from pathlib import Path

os.environ.pop("HYBRID_DEBUG", None)

from hybrid_compiler import CompileError, HybridCompiler


SOURCE = '''
from dataclasses import dataclass
from enum import Enum, IntEnum
from hybrid_compiler import compiled
import numpy as np

class StampType(Enum):
    RESISTOR = 0
    CAPACITOR = 1

class ValueKind(IntEnum):
    CONSTANT = 0
    INTERPOLATED = 1

@compiled
@dataclass
class Row:
    stamp_type: StampType
    value_kind: ValueKind
    values: np.ndarray[float, 1]

    @compiled
    def total(self) -> float:
        result = 0.0
        for value in self.values:
            result += value
        if self.stamp_type == StampType.CAPACITOR:
            result *= 2.0
        if self.value_kind == ValueKind.INTERPOLATED:
            result += 1.0
        return result
'''


def load(code: str, directory: str):
    path = Path(directory) / "hybrid_enum_compiled.py"
    path.write_text(code)
    spec = importlib.util.spec_from_file_location("hybrid_enum_compiled", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules["hybrid_enum_compiled"] = module
    spec.loader.exec_module(module)
    return module


def main() -> None:
    code = HybridCompiler().compile(SOURCE)
    assert "CONST_StampType_CAPACITOR = 1" in code
    assert "CONST_ValueKind_INTERPOLATED = 1" in code
    assert "class StampType" not in code

    with tempfile.TemporaryDirectory() as directory:
        module = load(code, directory)
        capacitor = module.Row(
            stamp_type=1,
            value_kind=1,
            values=__import__("numpy").array([1.0, 2.0]),
        )
        resistor = module.Row(
            stamp_type=0,
            value_kind=0,
            values=__import__("numpy").array([1.0, 2.0]),
        )
        assert capacitor.total() == 7.0
        assert resistor.total() == 3.0

    try:
        HybridCompiler().compile(
            "from enum import Enum\nclass Bad(Enum):\n    NAME = 'value'\n"
        )
    except CompileError:
        pass
    else:
        raise AssertionError("non-integer enum values must be rejected")

    print("ok  Enum and IntEnum lowering with Numba execution")


if __name__ == "__main__":
    main()
