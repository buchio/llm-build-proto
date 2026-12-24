from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto


class LexError(ValueError):
    pass


class TokenKind(Enum):
    NUMBER = auto()
    PLUS = auto()
    MINUS = auto()
    STAR = auto()
    SLASH = auto()
    LPAREN = auto()
    RPAREN = auto()
    EOF = auto()


@dataclass(frozen=True)
class Token:
    kind: TokenKind
    raw: str
    pos: int
    value: float | None = None


_SINGLE_CHAR: dict[str, TokenKind] = {
    "+": TokenKind.PLUS,
    "-": TokenKind.MINUS,
    "*": TokenKind.STAR,
    "/": TokenKind.SLASH,
    "(": TokenKind.LPAREN,
    ")": TokenKind.RPAREN,
}


def tokenize(text: str) -> list[Token]:
    tokens: list[Token] = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch.isspace():
            i += 1
            continue
        if ch in _SINGLE_CHAR:
            tokens.append(Token(_SINGLE_CHAR[ch], ch, i))
            i += 1
            continue
        if ch.isdigit():
            start = i
            dot_count = 0
            while i < n and (text[i].isdigit() or text[i] == "."):
                if text[i] == ".":
                    dot_count += 1
                i += 1
            raw = text[start:i]
            if dot_count > 1 or raw.endswith("."):
                raise LexError(f"invalid number {raw!r} at position {start}")
            tokens.append(Token(TokenKind.NUMBER, raw, start, float(raw)))
            continue
        if ch == ".":
            raise LexError(f"invalid number starting with '.' at position {i}")
        raise LexError(f"unexpected character {ch!r} at position {i}")
    tokens.append(Token(TokenKind.EOF, "", n))
    return tokens
