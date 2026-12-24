import unittest

from calc_pkg.lexer import tokenize
from calc_pkg.parser import BinaryExpr, ParseError, UnaryExpr, parse


class TestParser(unittest.TestCase):
    def test_precedence(self) -> None:
        expr = parse(tokenize("1 + -2 * 3"))
        self.assertIsInstance(expr, BinaryExpr)
        assert isinstance(expr, BinaryExpr)
        self.assertEqual(expr.op, "+")
        self.assertIsInstance(expr.right, BinaryExpr)
        assert isinstance(expr.right, BinaryExpr)
        self.assertEqual(expr.right.op, "*")
        self.assertIsInstance(expr.right.left, UnaryExpr)

    def test_syntax_errors(self) -> None:
        for bad in ("", "(1 + 2", "1 2", "1 + * 2"):
            with self.assertRaises(ParseError) as ctx:
                parse(tokenize(bad))
            self.assertIn("syntax error", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
