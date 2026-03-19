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
        """Check if the node is a type check (isinstance or type comparison)"""
        # Check for isinstance() calls
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id == "isinstance":
                return True
        
        # Check for type() comparisons
        if isinstance(node, ast.Compare):
            # Check if left side is type() call
            if isinstance(node.left, ast.Call):
                if isinstance(node.left.func, ast.Name) and node.left.func.id == "type":
                    return True
        
        return False

    def _check_is_raise_other_than_typeerror(self, node: ast.Raise) -> bool:
        """Check if the raise statement is raising something other than TypeError"""
        if node.exc is None:
            return False
        
        # Check if it's raising a Name (e.g., raise ValueError)
        if isinstance(node.exc, ast.Name):
            return node.exc.id not in ("TypeError", "type")
        
        # Check if it's raising an attribute (e.g., raise SomeException.ValueError)
        if isinstance(node.exc, ast.Attribute):
            # If it's just TypeError, it's fine
            if isinstance(node.exc.value, ast.Name) and node.exc.value.id == "TypeError":
                return False
            return True
        
        # Check if it's raising a Call (e.g., raise ValueError("message"))
        if isinstance(node.exc, ast.Call):
            if isinstance(node.exc.func, ast.Name):
                return node.exc.func.id not in ("TypeError", "type")
            if isinstance(node.exc.func, ast.Attribute):
                # If it's SomeException.TypeError, it's fine
                if isinstance(node.exc.func.value, ast.Name):
                    return node.exc.func.value.id != "TypeError"
        
        return True

    def _check_for_raises(self, node: ast.stmt) -> None:
        """Check if a statement contains a raise other than TypeError"""
        for child in ast.walk(node):
            if isinstance(child, ast.Raise):
                if self._check_is_raise_other_than_typeerror(child):
                    self.add_violation(node)

    def visit_If(self, node: ast.If) -> None:
        """Visit an If node and check for type checks followed by non-TypeError raises"""
        # Check if the condition is a type check
        if self._is_checking_type(node.test):
            # Check the body (if branch) for raises
            for stmt in node.body:
                self._check_for_raises(stmt)
            
            # Check the orelse (else/elif branch) for raises
            for stmt in node.orelse:
                self._check_for_raises(stmt)
