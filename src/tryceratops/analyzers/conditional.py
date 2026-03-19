import ast
from typing import Union

from tryceratops.violations import codes

from .base import BaseAnalyzer

STANDARD_NON_TYPE_ERROR_IDS = (
    "ArithmeticError",
    "AssertionError",
    "AttributeError",
    "BufferError",
    "EOFError",
    "Exception",
    "ImportError",
    "LookupError",
    "MemoryError",
    "NameError",
    "ReferenceError",
    "RuntimeError",
    "SyntaxError",
    "SystemError",
    "ValueError",
)


class PreferTypeErrorAnalyzer(BaseAnalyzer):
    violation_code = codes.PREFER_TYPE_ERROR

    def _check_for_raises(self, node: ast.stmt) -> None:
        for stm in ast.iter_child_nodes(node):
            if isinstance(stm, ast.Raise):
                self._check_is_raise_other_than_typeerror(stm)
        if isinstance(node, ast.If):
            for stm in node.orelse:
                self._check_for_raises(stm)

    def visit_If(self, node: ast.If) -> None:
        if not self._is_checking_type(node):
            self._check_for_raises(node)
