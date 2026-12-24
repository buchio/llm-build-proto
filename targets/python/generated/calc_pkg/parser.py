from __future__ import annotations

from dataclasses import dataclass
from typing import Union

from calc_pkg.lexer import Token, TokenKind


class ParseError(ValueError):
    pass


@dataclass(frozen=True)
class NumberExpr:
    value: float


@dataclass(frozen=True)
class UnaryExpr:
    op: str
    operand: Expr


@dataclass(frozen=True)
class BinaryExpr:
    op: str
    left: Expr
    right: Expr


Expr = Union[NumberExpr, UnaryExpr, BinaryExpr]


class _Parser:
    def __init__(self, tokens: list[Token]) -> None:
        self._tokens = tokens
        self._pos = 0

    def _peek(self) -> Token:
        return self._tokens[self._pos]

    def _advance(self) -> Token:
        tok = self._tokens[self._pos]
        if self._pos < len(self._tokens) - 1:
            self._pos += 1
        return tok

    def parse(self) -> Expr:
        if not self._tokens or self._peek().kind == TokenKind.EOF:
            raise ParseError("syntax error: empty expression")
        expr = self._parse_add_sub()
        if self._peek().kind != TokenKind.EOF:
            tok = self._peek()
            raise ParseError(f"syntax error: unexpected token {tok.raw!r} at position {tok.pos}")
        return expr

    def _parse_add_sub(self) -> Expr:
        left = self._parse_mul_div()
        while self._peek().kind in (TokenKind.PLUS, TokenKind.MINUS):
            op = self._advance().raw
            right = self._parse_mul_div()
            left = BinaryExpr(op=op, left=left, right=right)
        return left

    def _parse_mul_div(self) -> Expr:
        left = self._parse_unary()
        while self._peek().kind in (TokenKind.STAR, TokenKind.SLASH):
            op = self._advance().raw
            right = self._parse_unary()
            left = BinaryExpr(op=op, left=left, right=right)
        return left

    def _parse_unary(self) -> Expr:
        if self._peek().kind == TokenKind.MINUS:
            self._advance()
            return UnaryExpr(op="-", operand=self._parse_unary())
        return self._parse_primary()

    def _parse_primary(self) -> Expr:
        tok = self._peek()
        if tok.kind == TokenKind.NUMBER:
            self._advance()
            assert tok.value is not None
            return NumberExpr(value=tok.value)
        if tok.kind == TokenKind.LPAREN:
            self._advance()
            inner = self._parse_add_sub()
            if self._peek().kind != TokenKind.RPAREN:
                raise ParseError("syntax error: missing closing ')'")
            self._advance()
            return inner
        raise ParseError(f"syntax error: unexpected token {tok.raw!r} at position {tok.pos}")


def parse(tokens: list[Token]) -> Expr:
    return _Parser(tokens).parse()
