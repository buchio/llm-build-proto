package parser

import (
	"strings"
	"testing"

	"calc/internal/lexer"
)

func TestParsePrecedenceAndUnary(t *testing.T) {
	toks, err := lexer.Tokenize("1 + -2 * 3")
	if err != nil {
		t.Fatalf("tokenize failed: %v", err)
	}
	node, err := Parse(toks)
	if err != nil {
		t.Fatalf("parse failed: %v", err)
	}
	bin, ok := node.(BinaryNode)
	if !ok || bin.Op != "+" {
		t.Fatalf("expected top BinaryNode '+', got %#v", node)
	}
	mul, ok := bin.Right.(BinaryNode)
	if !ok || mul.Op != "*" {
		t.Fatalf("expected right BinaryNode '*', got %#v", bin.Right)
	}
	if _, ok := mul.Left.(UnaryNode); !ok {
		t.Fatalf("expected UnaryNode on mul.Left, got %#v", mul.Left)
	}
}

func TestParseErrors(t *testing.T) {
	for _, expr := range []string{"", "(1 + 2", "1 2", "1 + * 2"} {
		toks, err := lexer.Tokenize(expr)
		if err != nil {
			t.Fatalf("tokenize(%q) failed: %v", expr, err)
		}
		_, err = Parse(toks)
		if err == nil || !strings.Contains(err.Error(), "syntax error") {
			t.Errorf("Parse(%q) err = %v, want syntax error", expr, err)
		}
	}
}
