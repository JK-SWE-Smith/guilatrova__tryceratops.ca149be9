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

    def _is_checking_type(self, node: Union[ast.stmt, ast.expr]) -> bool:
        if not isinstance(node, ast.If):
            return False
    
        test = node.test
    
        # Check for isinstance(x, SomeType)
        if isinstance(test, ast.Call):
            if isinstance(test.func, ast.Name) and test.func.id == 'isinstance':
                return True
    
        # Check for type(x) == SomeType or type(x) is SomeType
        if isinstance(test, ast.Compare):
            if isinstance(test.left, ast.Call):
                if isinstance(test.left.func, ast.Name) and test.left.func.id == 'type':
                    return True
    
        return False

    def _check_is_raise_other_than_typeerror(self, node: ast.Raise) -> None:
        if isinstance(node.exc, ast.Call):
            if isinstance(node.exc.func, ast.Name):
                if node.exc.func.id in STANDARD_NON_TYPE_ERROR_IDS:
                    self._mark_violation(node.exc.func)
        elif isinstance(node.exc, ast.Name):
            if node.exc.id in STANDARD_NON_TYPE_ERROR_IDS:
                self._mark_violation(node.exc)

    def _check_for_raises(self, node: ast.stmt) -> None:
        """Check if the else branch of an if statement raises an exception other than TypeError."""
        if isinstance(node, ast.If):
            for stmt in node.orelse:
                if isinstance(stmt, ast.Raise):
                    self._check_is_raise_other_than_typeerror(stmt)

    def visit_If(self, node: ast.If) -> None:
        if self._is_checking_type(node):
            self._check_for_raises(node)
