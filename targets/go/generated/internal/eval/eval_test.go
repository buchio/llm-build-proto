package eval

import (
	"strings"
	"testing"

	"calc/internal/lexer"
	"calc/internal/parser"
)

func evalExpr(t *testing.T, expr string) (string, error) {
	t.Helper()
	toks, err := lexer.Tokenize(expr)
	if err != nil {
		return "", err
	}
	ast, err := parser.Parse(toks)
	if err != nil {
		return "", err
	}
	v, err := Eval(ast)
	if err != nil {
		return "", err
	}
	return FormatResult(v), nil
}

func TestEvalValidCases(t *testing.T) {
	for _, tc := range []struct {
		expr string
		want string
	}{
		{"1 + 2 * 3", "7"},
		{"20 / 4 / 2", "2.5"},
		{"-0", "0"},
		{"6 / 2", "3"},
	} {
		got, err := evalExpr(t, tc.expr)
		if err != nil {
			t.Fatalf("evalExpr(%q) error: %v", tc.expr, err)
		}
		if got != tc.want {
			t.Errorf("evalExpr(%q) = %q, want %q", tc.expr, got, tc.want)
		}
	}
}

func TestEvalErrorCases(t *testing.T) {
	for _, tc := range []struct {
		expr string
		sub  string
	}{
		{"1 / 0", "division by zero"},
		{"100000000 * 100000000", "overflow error"},
	} {
		_, err := evalExpr(t, tc.expr)
		if err == nil || !strings.Contains(err.Error(), tc.sub) {
			t.Errorf("evalExpr(%q) err = %v, want substring %q", tc.expr, err, tc.sub)
		}
	}
}
