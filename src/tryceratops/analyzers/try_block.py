import ast
from typing import Generator

from tryceratops.violations import codes

from .base import BaseAnalyzer, visit_error_handler


class TryConsiderElseAnalyzer(BaseAnalyzer):
    violation_code = codes.CONSIDER_ELSE

    @visit_error_handler
    def visit_Try(self, node: ast.Try) -> None:
        *_, last_child = node.body
        theres_more_children = len(node.body) > 1

        has_except_block = bool(node.handlers)

        if has_except_block:
            if isinstance(last_child, ast.Return) and theres_more_children:
                self._mark_violation(last_child)

        self.generic_visit(node)


class TryShouldntRaiseAnalyzer(BaseAnalyzer):
    violation_code = codes.RAISE_WITHIN_TRY

    def _iter_body(self, node: ast.Try) ->Generator[ast.AST, None, None]:
        """Iterate over the body of a try block."""
        yield from node.body

    @visit_error_handler
    def visit_Try(self, node: ast.Try) ->None:
        """Check for raise statements within try blocks."""
        for stmt in self._iter_body(node):
            if isinstance(stmt, ast.Raise):
                self._mark_violation(stmt)
        
        self.generic_visit(node)
