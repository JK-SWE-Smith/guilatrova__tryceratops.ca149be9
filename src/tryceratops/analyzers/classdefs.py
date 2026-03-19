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
    def visit_ClassDef(self, node: ast.ClassDef) ->t.Any:
        """TODO: Implement this function"""
        # Check if the class has any of the pickle-related methods
        has_reduce = self._find_method(node, "__reduce__")
        has_reduce_ex = self._find_method(node, "__reduce_ex__")
        has_getstate = self._find_method(node, "__getstate__")
        has_setstate = self._find_method(node, "__setstate__")

        # If none of the pickle methods are found, mark a violation
        if not any([has_reduce, has_reduce_ex, has_getstate, has_setstate]):
            self._mark_violation(node)


class InheritFromBaseAnalyzer(BaseAnalyzer):
    violation_code = codes.ALLOWED_BASE_EXCEPTION
    violation_type = InheritFromNonBaseViolation

    @visit_error_handler
    def visit_ClassDef(self, node: ast.ClassDef) -> t.Any:
        settings = t.cast(GlobalSettings, self._settings)
        if not settings.allowed_base_exceptions:
            return self.generic_visit(node)

        is_exc = any([base for base in node.bases if getattr(base, "id", None) == "Exception"])
        if is_exc is False:
            return self.generic_visit(node)

        if node.name not in settings.allowed_base_exceptions:
            self._mark_violation(
                node,
                class_name=node.name,
                allowed_bases=settings.allowed_base_exceptions,
            )
