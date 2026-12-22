"""Debug-mode test for dataclass lowering in the hybrid compiler."""

import os

os.environ["HYBRID_DEBUG"] = "1"

import numpy as np

from hybrid_compiler import HybridCompiler


SOURCE = '''
from dataclasses import dataclass
from hybrid_compiler import compiled
import numpy as np

@compiled
@dataclass
class Measurement:
    value: float
    values: np.ndarray[float, 1]
    scale: float = 2.0

    def __post_init__(self):
        self.value = self.value * self.scale

    @compiled
    def total(self) -> float:
        result = self.value
        for item in self.values:
            result += item
        return result
'''


def main() -> None:
    code = HybridCompiler().compile(SOURCE)
    namespace = {"__name__": "hybrid_dataclass_test"}
    exec(code, namespace)

    measurement = namespace["Measurement"](
        value=3.0, values=np.array([1.0, 2.0])
    )

    assert measurement.total() == 9.0
    print("ok  hybrid dataclass defaults, post-init, and array fields")


if __name__ == "__main__":
    main()
