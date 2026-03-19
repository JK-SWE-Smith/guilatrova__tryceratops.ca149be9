import ast
import typing as t
from abc import ABC, abstractmethod

from tryceratops.processors import Processor
from tryceratops.settings import GlobalSettings
from tryceratops.violations import Violation

from .exceptions import AnalyzerVisitException


class BaseAnalyzer(ABC, Processor, ast.NodeVisitor):
    violation_type: t.Type[Violation] = Violation

    def __init__(self, settings: t.Optional[GlobalSettings]=None) ->None:
        """TODO: Implement this function"""
        super().__init__()
        self.settings = settings
        self.violations: t.List[Violation] = []

    def _mark_violation(self, *nodes: ast.AST, **kwargs: t.Any) ->None:
        """TODO: Implement this function"""
        violation = self.violation_type(*nodes, **kwargs)
        self.violations.append(violation)

    def check(self, tree: ast.AST, filename: str) ->t.List[Violation]:
        """TODO: Implement this function"""
        self.violations = []
        self.filename = filename
        self.visit(tree)
        return self.violations


class StmtBodyProtocol(t.Protocol):
    body: t.List[ast.stmt]


def visit_error_handler(func: t.Callable[[BaseAnalyzer, t.Any], t.Any]):  # noqa: ANN201
    def _func(instance: t.Any, node: ast.stmt) -> None:  # noqa: ANN401
        try:
            return func(instance, node)
        except Exception as ex:
            raise AnalyzerVisitException(node) from ex

    return _func


class BaseRaiseCallableAnalyzer(BaseAnalyzer, ABC):
    @abstractmethod
    def _check_raise_callable(self, node: ast.Raise, exc: ast.Call, func: ast.Name) -> None:
        pass

    @visit_error_handler
    def visit_Raise(self, node: ast.Raise) -> None:
        if exc := node.exc:
            if isinstance(exc, ast.Call):
                if isinstance(exc.func, ast.Name):
                    self._check_raise_callable(node, exc, exc.func)

        self.generic_visit(node)
