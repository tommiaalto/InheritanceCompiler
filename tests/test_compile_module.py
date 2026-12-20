import sys
import tempfile
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

from InheritanceCompiler import compile_module


class CompileModuleTests(unittest.TestCase):
    def test_multi_module_output_has_valid_future_imports(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            package_directory = Path(temporary_directory)
            (package_directory / '__init__.py').write_text('')
            (package_directory / 'first.py').write_text(
                '"""First module."""\n'
                'from __future__ import annotations\n\n'
                'class First:\n'
                '    value: float\n\n'
                '    def __init__(self, value: float):\n'
                '        self.value = value\n'
            )
            (package_directory / 'second.py').write_text(
                'from __future__ import annotations\n\n'
                'class Second:\n'
                '    value: float\n\n'
                '    def __init__(self, value: float):\n'
                '        self.value = value\n'
            )

            compile_module(str(package_directory))
            jit_code = (package_directory / '_compiled_jit.py').read_text()

            compile(jit_code, '<compiled_jit>', 'exec')


if __name__ == '__main__':
    unittest.main()
