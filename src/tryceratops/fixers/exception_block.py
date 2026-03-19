import ast
import re
import typing as t

from tryceratops.violations import codes
from tryceratops.violations.violations import (
    RaiseWithoutCauseViolation,
    VerboseReraiseViolation,
    Violation,
)

from .base import BaseFixer


class VerboseReraiseFixer(BaseFixer[VerboseReraiseViolation]):
    violation_code = codes.VERBOSE_RERAISE

    def perform_fix(self, lines: t.List[str], violation: VerboseReraiseViolation) -> t.List[str]:
        all_lines = lines[:]

        guilty_line = all_lines[violation.line - 1]
        new_line = re.sub(rf"raise {violation.exception_name}", "raise", guilty_line)
        all_lines[violation.line - 1] = new_line

        return all_lines


class RaiseWithoutCauseFixer(BaseFixer[RaiseWithoutCauseViolation]):
    violation_code = codes.RERAISE_NO_CAUSE
    exception_name_to_create = 'ex'

    def _fix_except_handler(self, all_lines: t.List[str], offending_node:
        ast.ExceptHandler) ->None:
        """Fix the except handler to capture the exception"""
        # Get the line number of the except handler (1-indexed)
        except_line_num = offending_node.lineno - 1
        except_line = all_lines[except_line_num]
        
        # Check if the except handler already captures the exception
        if offending_node.name is None:
            # Add 'as <exception_name>' to the except handler
            # The line typically ends with ':' like 'except Exception:'
            if except_line.rstrip().endswith(':'):
                # Find where to insert the 'as' clause
                new_line = except_line.rstrip()[:-1] + f' as {self.exception_name_to_create}:'
                all_lines[except_line_num] = new_line

    def _fix_raise_no_cause(self, all_lines: t.List[str], violation:
        RaiseWithoutCauseViolation, exception_name: str) ->None:
        """Fix the raise statement to include the cause"""
        # Get the line number of the raise statement (1-indexed)
        raise_line_num = violation.line - 1
        raise_line = all_lines[raise_line_num]
        
        # Add 'from <exception_name>' to the raise statement
        # The line should end with the raise statement, possibly with trailing whitespace
        new_line = raise_line.rstrip() + f' from {exception_name}'
        all_lines[raise_line_num] = new_line

    def perform_fix(self, lines: t.List[str], violation:
        RaiseWithoutCauseViolation) ->t.List[str]:
        """Perform the fix for raise without cause violation"""
        all_lines = lines[:]
        
        # Get the AST node from the violation
        offending_node = violation.node
        
        # Fix the except handler to capture the exception
        self._fix_except_handler(all_lines, offending_node)
        
        # Fix the raise statement to include the cause
        self._fix_raise_no_cause(all_lines, violation, self.exception_name_to_create)
        
        return all_lines


class LoggerErrorFixer(BaseFixer[Violation]):
    violation_code = codes.USE_LOGGING_EXCEPTION

    def perform_fix(self, lines: t.List[str], violation: Violation) ->t.List[str]:
        """TODO: Implement this function"""
        all_lines = lines[:]

        guilty_line = all_lines[violation.line - 1]
        new_line = re.sub(
            r"logger\.error\((.*),\s*exc_info=True\)",
            r"logger.exception(\1)",
            guilty_line
        )
        all_lines[violation.line - 1] = new_line

        return all_lines
