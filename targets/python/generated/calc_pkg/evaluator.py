from __future__ import annotations

import math

from calc_pkg.parser import BinaryExpr, Expr, NumberExpr, UnaryExpr


class EvalError(ValueError):
    pass


def _check_finite_range(val: float) -> float:
    if not math.isfinite(val) or abs(val) >= 1e15:
        raise EvalError("overflow error")
    return val


def evaluate(expr: Expr) -> float:
    if isinstance(expr, NumberExpr):
        return _check_finite_range(expr.value)
    if isinstance(expr, UnaryExpr):
        val = evaluate(expr.operand)
        if expr.op == "-":
            return _check_finite_range(-val)
        raise EvalError(f"unknown unary operator {expr.op!r}")
    if isinstance(expr, BinaryExpr):
        left = evaluate(expr.left)
        right = evaluate(expr.right)
        if expr.op == "+":
            return _check_finite_range(left + right)
        if expr.op == "-":
            return _check_finite_range(left - right)
        if expr.op == "*":
            return _check_finite_range(left * right)
        if expr.op == "/":
            if right == 0.0:
                raise EvalError("division by zero")
            return _check_finite_range(left / right)
        raise EvalError(f"unknown binary operator {expr.op!r}")
    raise EvalError(f"unsupported expression {expr!r}")


def format_result(value: float) -> str:
    if value == 0.0:
        return "0"
    if math.isfinite(value) and value.is_integer():
        return str(int(value))
    return f"{value:.15g}"
