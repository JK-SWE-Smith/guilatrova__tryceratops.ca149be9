import ast
import typing as t

from tryceratops.settings import GlobalSettings
from tryceratops.violations import codes
from tryceratops.violations.violations import InheritFromNonBaseViolation

from .base import BaseAnalyzer, visit_error_handler


class NonPickableAnalyzer(BaseAnalyzer):
    violation_code = codes.NON_PICKABLE_CLASS

    def _find_method(self, node: ast.ClassDef, name: str) -> t.Optional[ast.FunctionDef]:
        for method in node.body:
            if isinstance(method, ast.FunctionDef) and method.name == name:
                return method

        return None

    @visit_error_handler
    def visit_ClassDef(self, node: ast.ClassDef) -> t.Any:
        is_exc = any([base for base in node.bases if getattr(base, "id", None) == "Exception"])
        if is_exc is False:
            return self.generic_visit(node)

        init_method = self._find_method(node, "__init__")
        if init_method is None:
            return self.generic_visit(node)

        reduce_method = self._find_method(node, "__reduce__")
        if reduce_method is not None:
            # Good enough to say this is not a violation
            return self.generic_visit(node)

        # First arg would be self
        has_more_than_one_arg = len(init_method.args.args) > 1
        if has_more_than_one_arg is False:
            return self.generic_visit(node)

        _, second_arg, *remaining_args = init_method.args.args
        if (
            len(remaining_args) > 0
            or second_arg.annotation
            and getattr(second_arg.annotation, "id", None) != "str"
        ):
            # Pickle would break for non string args or for more than 1 arg
            self._mark_violation(node)


class InheritFromBaseAnalyzer(BaseAnalyzer):
    violation_code = codes.ALLOWED_BASE_EXCEPTION
    violation_type = InheritFromNonBaseViolation

    @visit_error_handler
    def visit_ClassDef(self, node: ast.ClassDef) ->t.Any:
        """TODO: Implement this function"""
        # Check if this class inherits from Exception or BaseException
        is_exception = any(
            base for base in node.bases 
            if getattr(base, "id", None) in ("Exception", "BaseException")
        )
    
        if not is_exception:
            return self.generic_visit(node)
    
        # Check if any base is a custom exception (not a standard library base)
        # Standard library bases would be things like BaseException, Exception,
        # or built-in exceptions like ValueError, TypeError, etc.
        # Custom exceptions would be user-defined classes that inherit from Exception
        for base in node.bases:
            base_id = getattr(base, "id", None)
            if base_id in ("Exception", "BaseException"):
                continue
        
            # If the base has a name and it's not a known built-in, 
            # it might be a custom exception
            if base_id is not None:
                # This is a named base (like a built-in exception or custom exception)
                # We need to check if it's a standard library exception
                # For now, we'll mark it as a violation if it's not BaseException or Exception
                # because custom exceptions shouldn't be used as base classes
                self._mark_violation(node)
                return self.generic_visit(node)
    
        return self.generic_visit(node)
