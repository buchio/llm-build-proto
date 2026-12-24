package eval

import (
	"fmt"
	"math"
	"strconv"

	"calc/internal/parser"
)

func Eval(node parser.Node) (float64, error) {
	switch n := node.(type) {
	case parser.NumberNode:
		return n.Value, nil
	case parser.UnaryNode:
		v, err := Eval(n.Operand)
		if err != nil {
			return 0, err
		}
		if n.Op == "-" {
			return -v, nil
		}
		return 0, fmt.Errorf("unknown unary operator %q", n.Op)
	case parser.BinaryNode:
		l, err := Eval(n.Left)
		if err != nil {
			return 0, err
		}
		r, err := Eval(n.Right)
		if err != nil {
			return 0, err
		}
		switch n.Op {
		case "+":
			return l + r, nil
		case "-":
			return l - r, nil
		case "*":
			return l * r, nil
		case "/":
			if r == 0 {
				return 0, fmt.Errorf("division by zero")
			}
			return l / r, nil
		default:
			return 0, fmt.Errorf("unknown binary operator %q", n.Op)
		}
	default:
		return 0, fmt.Errorf("unsupported AST node %T", node)
	}
}

func FormatResult(v float64) string {
	if v == 0 {
		return "0"
	}
	if !math.IsNaN(v) && !math.IsInf(v, 0) && math.Trunc(v) == v && math.Abs(v) < 1e15 {
		return strconv.FormatInt(int64(v), 10)
	}
	return strconv.FormatFloat(v, 'f', -1, 64)
}
