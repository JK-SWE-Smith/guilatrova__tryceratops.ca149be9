import ast
import typing as t

from tryceratops.settings import GlobalSettings
from tryceratops.violations import codes
from tryceratops.violations.violations import InheritFromNonBaseViolation

from .base import BaseAnalyzer, visit_error_handler


class NonPickableAnalyzer(BaseAnalyzer):
    violation_code = codes.NON_PICKABLE_CLASS

    def _find_method(self, node: ast.ClassDef, name: str) -> t.Optional[ast.FunctionDef]:
        """Find a method in the class by name."""
        for item in node.body:
            if isinstance(item, ast.FunctionDef) and item.name == name:
                return item
        return None

    @visit_error_handler
    def visit_ClassDef(self, node: ast.ClassDef) -> t.Any:
        """Check if a class is picklable."""
        # Methods that make a class picklable
        pickle_methods = (
            "__reduce__",
            "__reduce_ex__",
            "__getstate__",
            "__setstate__",
            "__getnewargs__",
            "__getnewargs_ex__",
        )

        # Check if the class has any pickle-related method
        has_pickle_method = any(
            self._find_method(node, method_name) is not None
            for method_name in pickle_methods
        )

        if has_pickle_method:
            return self.generic_visit(node)

        # Check if any base class provides pickle methods
        # (we can't easily check this statically without resolving the base classes,
        # so we'll mark it as a potential violation)
        self._mark_violation(node, class_name=node.name)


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
