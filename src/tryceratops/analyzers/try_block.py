import ast
from typing import Generator

from tryceratops.violations import codes

from .base import BaseAnalyzer, visit_error_handler


class TryConsiderElseAnalyzer(BaseAnalyzer):
    violation_code = codes.CONSIDER_ELSE

    @visit_error_handler
    def visit_Try(self, node: ast.Try) -> None:
        """TODO: Implement this function"""
        # Only consider if there are exception handlers
        if not node.handlers:
            return
    
        # If there's already an else block, no need to suggest one
        if node.orelse:
            return
    
        # Mark the violation on the try node itself
        self._mark_violation(node)
    
        self.generic_visit(node)


class TryShouldntRaiseAnalyzer(BaseAnalyzer):
    violation_code = codes.RAISE_WITHIN_TRY

    def _iter_body(self, node: ast.Try) -> Generator[ast.AST, None, None]:
        for body_child in node.handlers:
            yield body_child
            yield from ast.iter_child_nodes(body_child)

    @visit_error_handler
    def visit_Try(self, node: ast.Try) -> None:
        raises_within_try = [
            child for child in self._iter_body(node) if isinstance(child, ast.Raise)
        ]

        self._mark_violation(*raises_within_try)

        self.generic_visit(node)
