import unittest

from calc_pkg.lexer import LexError, TokenKind, tokenize


class TestLexer(unittest.TestCase):
    def test_valid_tokens(self) -> None:
        toks = tokenize(" 1 + 2.5 * (3 - 4) / 5 ")
        kinds = [t.kind for t in toks]
        self.assertEqual(
            kinds,
            [
                TokenKind.NUMBER,
                TokenKind.PLUS,
                TokenKind.NUMBER,
                TokenKind.STAR,
                TokenKind.LPAREN,
                TokenKind.NUMBER,
                TokenKind.MINUS,
                TokenKind.NUMBER,
                TokenKind.RPAREN,
                TokenKind.SLASH,
                TokenKind.NUMBER,
                TokenKind.EOF,
            ],
        )

    def test_invalid_inputs(self) -> None:
        for bad, expected in [
            ("1 + @", "unexpected character"),
            (".5", "invalid number"),
            ("1.2.3", "invalid number"),
            ("4.", "invalid number"),
        ]:
            with self.assertRaises(LexError) as ctx:
                tokenize(bad)
            self.assertIn(expected, str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
