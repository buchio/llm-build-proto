package eval

import (
	"errors"
	"fmt"
	"math"
	"strconv"

	"calc/internal/parser"
)

const overflowLimit = 1e15

var (
	errDivByZero = errors.New("division by zero")
	errOverflow  = errors.New("overflow error")
)

func guardRange(v float64) (float64, error) {
	if math.IsNaN(v) || math.IsInf(v, 0) || math.Abs(v) >= overflowLimit {
		return 0, errOverflow
	}
	return v, nil
}

// Eval evaluates a parsed AST according to specs/units/eval.md.
func Eval(root parser.Node) (float64, error) {
	switch node := root.(type) {
	case parser.NumberNode:
		return guardRange(node.Value)
	case parser.UnaryNode:
		val, err := Eval(node.Operand)
		if err != nil {
			return 0, err
		}
		if node.Op != "-" {
			return 0, fmt.Errorf("unsupported unary operator %q", node.Op)
		}
		return guardRange(-val)
	case parser.BinaryNode:
		lhs, err := Eval(node.Left)
		if err != nil {
			return 0, err
		}
		rhs, err := Eval(node.Right)
		if err != nil {
			return 0, err
		}
		var out float64
		switch node.Op {
		case "+":
			out = lhs + rhs
		case "-":
			out = lhs - rhs
		case "*":
			out = lhs * rhs
		case "/":
			if rhs == 0 {
				return 0, errDivByZero
			}
			out = lhs / rhs
		default:
			return 0, fmt.Errorf("unsupported binary operator %q", node.Op)
		}
		return guardRange(out)
	default:
		return 0, fmt.Errorf("unexpected AST node %T", root)
	}
}

// FormatResult formats finite float64 results per specs/units/eval.md.
func FormatResult(v float64) string {
	if v == 0 {
		return "0"
	}
	if math.Trunc(v) == v {
		return strconv.FormatInt(int64(v), 10)
	}
	return strconv.FormatFloat(v, 'f', -1, 64)
}
