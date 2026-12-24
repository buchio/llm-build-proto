import unittest

from calc_pkg.evaluator import EvalError, evaluate, format_result
from calc_pkg.lexer import tokenize
from calc_pkg.parser import parse


class TestEvaluator(unittest.TestCase):
    def test_eval_and_format(self) -> None:
        for expr, expected in [
            ("1 + 2 * 3", "7"),
            ("20 / 4 / 2", "2.5"),
            ("-0", "0"),
            ("6 / 2", "3"),
        ]:
            got = format_result(evaluate(parse(tokenize(expr))))
            self.assertEqual(got, expected)

    def test_div_by_zero(self) -> None:
        with self.assertRaises(EvalError) as ctx:
            evaluate(parse(tokenize("1 / 0")))
        self.assertIn("division by zero", str(ctx.exception))

    def test_overflow(self) -> None:
        with self.assertRaises(EvalError) as ctx:
            evaluate(parse(tokenize("100000000 * 100000000")))
        self.assertIn("overflow error", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
