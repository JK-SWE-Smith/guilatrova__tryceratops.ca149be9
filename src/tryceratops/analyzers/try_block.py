import ast
from typing import Generator

from tryceratops.violations import codes

from .base import BaseAnalyzer, visit_error_handler


import ast
from typing import Generator

from tryceratops.violations import codes

from .base import BaseAnalyzer, visit_error_handler


class TryConsiderElseAnalyzer(BaseAnalyzer):
    violation_code = codes.CONSIDER_ELSE

    @visit_error_handler
    def visit_Try(self, node: ast.Try) ->None:
        """Check if there's code in the try body that doesn't raise exceptions
        and could be moved to an else block."""
        if not node.orelse and node.handlers:
            # Check if any statement in the try body doesn't raise exceptions
            for stmt in node.body:
                if not self._could_raise(stmt):
                    self._mark_violation(node)
                    break

    def _could_raise(self, node: ast.AST) -> bool:
        """Check if a statement could raise an exception."""
        # Simple assignments, pass, and constants don't raise
        if isinstance(node, (ast.Assign, ast.Pass, ast.Constant, ast.Num, ast.Str, ast.Bytes)):
            return False
        # Name (variable reference) could raise if undefined, but typically we consider it might
        if isinstance(node, ast.Name):
            return True
        # Most other statements could raise
        return True


class TryShouldntRaiseAnalyzer(BaseAnalyzer):
    violation_code = codes.RAISE_WITHIN_TRY

    def _iter_body(self, node: ast.Try) -> Generator[ast.AST, None, None]:
        for body_child in node.body:
            yield body_child
            yield from ast.iter_child_nodes(body_child)

    @visit_error_handler
    def visit_Try(self, node: ast.Try) -> None:
        raises_within_try = [
            child for child in self._iter_body(node) if isinstance(child, ast.Raise)
        ]

        self._mark_violation(*raises_within_try)

        self.generic_visit(node)


class TryShouldntRaiseAnalyzer(BaseAnalyzer):
    violation_code = codes.RAISE_WITHIN_TRY

    def _iter_body(self, node: ast.Try) -> Generator[ast.AST, None, None]:
        for body_child in node.body:
            yield body_child
            yield from ast.iter_child_nodes(body_child)

    @visit_error_handler
    def visit_Try(self, node: ast.Try) -> None:
        raises_within_try = [
            child for child in self._iter_body(node) if isinstance(child, ast.Raise)
        ]

        self._mark_violation(*raises_within_try)

        self.generic_visit(node)
