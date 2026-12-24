#!/usr/bin/env python3
from __future__ import annotations

import sys

from calc_pkg.evaluator import EvalError, evaluate, format_result
from calc_pkg.lexer import LexError, tokenize
from calc_pkg.parser import ParseError, parse


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("usage error: expected exactly one expression argument", file=sys.stderr)
        return 1
    try:
        tokens = tokenize(argv[0])
        ast = parse(tokens)
        result = evaluate(ast)
    except (LexError, ParseError, EvalError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(format_result(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
