from __future__ import annotations

import math

from calc_pkg.parser import BinaryExpr, Expr, NumberExpr, UnaryExpr


class EvalError(ValueError):
    pass


def evaluate(expr: Expr) -> float:
    if isinstance(expr, NumberExpr):
        return expr.value
    if isinstance(expr, UnaryExpr):
        val = evaluate(expr.operand)
        if expr.op == "-":
            return -val
        raise EvalError(f"unknown unary operator {expr.op!r}")
    if isinstance(expr, BinaryExpr):
        left = evaluate(expr.left)
        right = evaluate(expr.right)
        if expr.op == "+":
            return left + right
        if expr.op == "-":
            return left - right
        if expr.op == "*":
            return left * right
        if expr.op == "/":
            if right == 0.0:
                raise EvalError("division by zero")
            return left / right
        raise EvalError(f"unknown binary operator {expr.op!r}")
    raise EvalError(f"unsupported expression {expr!r}")


def format_result(value: float) -> str:
    if value == 0.0:
        return "0"
    if math.isfinite(value) and value.is_integer():
        return str(int(value))
    return f"{value:.15g}"
