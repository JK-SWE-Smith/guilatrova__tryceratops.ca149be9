import ast
import re
import tokenize
from typing import Generator, Iterable, TextIO, Tuple

from tryceratops.settings import FileFilter, IgnoreViolation

IGNORE_TRYCERATOPS_TOKEN = "noqa"
IGNORE_TOKEN_PATT = r"noqa(: ?((TRY\d{3},? ?)+))?"


def _build_ignore_line(match: re.Match, location: Tuple[int, int]
    ) -> IgnoreViolation:
    """TODO: Implement this function"""
    codes = match.group(2)
    if codes:
        # Split by comma and clean up whitespace
        code_list = [c.strip() for c in codes.split(",") if c.strip()]
    else:
        code_list = []
    
    line, column = location
    return IgnoreViolation(line=line, column=column, codes=code_list)


def parse_ignore_tokens(
    tokens: Iterable[tokenize.TokenInfo],
) -> Generator[IgnoreViolation, None, None]:
    for token in tokens:
        toktype, tokval, start, *_ = token
        if toktype == tokenize.COMMENT:
            if match := re.search(IGNORE_TOKEN_PATT, tokval):
                yield _build_ignore_line(match, start)


def parse_ignore_comments_from_file(content: TextIO) -> Generator[IgnoreViolation, None, None]:
    tokens = tokenize.generate_tokens(content.readline)
    yield from parse_ignore_tokens(tokens)


def parse_tree(content: TextIO) -> ast.AST:
    return ast.parse(content.read())


def parse_file(filename: str) -> Tuple[ast.AST, FileFilter]:
    with open(filename, "r", encoding="utf-8") as content:
        tree = parse_tree(content)

        content.seek(0)
        ignore_lines = list(parse_ignore_comments_from_file(content))

        return tree, FileFilter(ignore_lines)
