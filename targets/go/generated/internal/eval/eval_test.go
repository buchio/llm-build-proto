package eval

import (
	"strings"
	"testing"

	"calc/internal/lexer"
	"calc/internal/parser"
)

func TestEvalAndFormat(t *testing.T) {
	cases := []struct {
		expr string
		want string
	}{
		{"1 + 2 * 3", "7"},
		{"20 / 4 / 2", "2.5"},
		{"-0", "0"},
		{"6 / 2", "3"},
	}
	for _, tc := range cases {
		toks, err := lexer.Tokenize(tc.expr)
		if err != nil {
			t.Fatalf("tokenize(%q): %v", tc.expr, err)
		}
		ast, err := parser.Parse(toks)
		if err != nil {
			t.Fatalf("parse(%q): %v", tc.expr, err)
		}
		got, err := Eval(ast)
		if err != nil {
			t.Fatalf("eval(%q): %v", tc.expr, err)
		}
		if s := FormatResult(got); s != tc.want {
			t.Errorf("eval(%q) = %q, want %q", tc.expr, s, tc.want)
		}
	}
}

func TestEvalDivByZero(t *testing.T) {
	toks, _ := lexer.Tokenize("1 / 0")
	ast, _ := parser.Parse(toks)
	_, err := Eval(ast)
	if err == nil || !strings.Contains(err.Error(), "division by zero") {
		t.Fatalf("expected division by zero error, got %v", err)
	}
}
