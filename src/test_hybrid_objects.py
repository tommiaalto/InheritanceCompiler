"""Tests for compiled object creation and object returns in both debug and Numba modes."""

import importlib.util
import sys
import tempfile
from pathlib import Path

from hybrid_compiler import HybridCompiler


SOURCE = '''
from dataclasses import dataclass
from hybrid_compiler import compiled

@compiled
@dataclass
class Counter:
    value: float
    step: float = 1.0

    @compiled
    def add(self, amount: float) -> float:
        self.value += amount
        return self.value

@compiled
class Factory:
    @compiled
    def make(self, value: float) -> Counter:
        c = Counter(value)
        c.add(2.0)
        return c

    @compiled
    def make_with_step(self, value: float, step: float) -> Counter:
        c = Counter(value, step)
        return c

    @compiled
    def identity(self, c: Counter) -> Counter:
        return c

    @compiled
    def self_identity(self) -> Factory:
        return self

    @compiled
    def none_or_identity(self, c: Counter, flag: bool) -> Counter:
        if flag:
            return c
        return None
'''


def load(code: str, name: str, directory: str):
    path = Path(directory) / f"{name}.py"
    path.write_text(code)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def main() -> None:
    code = HybridCompiler().compile(SOURCE)
    with tempfile.TemporaryDirectory() as directory:
        module = load(code, "_hybrid_objects_compiled", directory)
        factory = module.Factory()

        counter = factory.make(5.0)
        assert isinstance(counter, module.Counter)
        assert counter.value == 7.0
        assert counter.step == 1.0
        assert counter.add(1.0) == 8.0

        default_counter = factory.make_with_step(3.0, 1.0)
        assert default_counter.value == 3.0
        assert default_counter.step == 1.0

        custom_counter = factory.make_with_step(3.0, 4.0)
        assert custom_counter.step == 4.0

        assert factory.identity(counter) is counter
        assert factory.self_identity() is factory
        assert factory.none_or_identity(counter, False) is None
        assert factory.none_or_identity(counter, True) is counter

        counters = [factory.make(float(index)) for index in range(20)]
        for index, item in enumerate(counters):
            assert item.value == index + 2.0

    print("ok  compiled object creation, mutation, identity, defaults, and None returns")


if __name__ == "__main__":
    main()
