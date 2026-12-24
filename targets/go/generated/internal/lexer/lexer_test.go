package lexer

import (
	"strings"
	"testing"
)

func TestTokenizeValid(t *testing.T) {
	toks, err := Tokenize(" 12 + 3.5 * (4 - 2) / 1 ")
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	want := []TokenKind{
		TokenNumber, TokenPlus, TokenNumber, TokenStar,
		TokenLParen, TokenNumber, TokenMinus, TokenNumber, TokenRParen,
		TokenSlash, TokenNumber, TokenEOF,
	}
	if len(toks) != len(want) {
		t.Fatalf("got %d tokens, want %d", len(toks), len(want))
	}
	for i, k := range want {
		if toks[i].Kind != k {
			t.Errorf("token[%d] kind = %v, want %v", i, toks[i].Kind, k)
		}
	}
}

func TestTokenizeErrors(t *testing.T) {
	cases := []struct {
		input string
		sub   string
	}{
		{"1 + @", "unexpected character"},
		{".5", "invalid number"},
		{"1.2.3", "invalid number"},
		{"1.", "invalid number"},
	}
	for _, tc := range cases {
		_, err := Tokenize(tc.input)
		if err == nil || !strings.Contains(err.Error(), tc.sub) {
			t.Errorf("Tokenize(%q) err = %v, want substring %q", tc.input, err, tc.sub)
		}
	}
}
