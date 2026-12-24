package lexer

import (
	"fmt"
	"strconv"
	"unicode"
)

type TokenKind int

const (
	TokenEOF TokenKind = iota
	TokenNumber
	TokenPlus
	TokenMinus
	TokenStar
	TokenSlash
	TokenLParen
	TokenRParen
)

type Token struct {
	Kind  TokenKind
	Value float64
	Raw   string
	Pos   int
}

func Tokenize(input string) ([]Token, error) {
	var tokens []Token
	runes := []rune(input)
	i := 0
	for i < len(runes) {
		ch := runes[i]
		if unicode.IsSpace(ch) {
			i++
			continue
		}
		switch ch {
		case '+':
			tokens = append(tokens, Token{Kind: TokenPlus, Raw: "+", Pos: i})
			i++
		case '-':
			tokens = append(tokens, Token{Kind: TokenMinus, Raw: "-", Pos: i})
			i++
		case '*':
			tokens = append(tokens, Token{Kind: TokenStar, Raw: "*", Pos: i})
			i++
		case '/':
			tokens = append(tokens, Token{Kind: TokenSlash, Raw: "/", Pos: i})
			i++
		case '(':
			tokens = append(tokens, Token{Kind: TokenLParen, Raw: "(", Pos: i})
			i++
		case ')':
			tokens = append(tokens, Token{Kind: TokenRParen, Raw: ")", Pos: i})
			i++
		default:
			if unicode.IsDigit(ch) {
				start := i
				dots := 0
				for i < len(runes) && (unicode.IsDigit(runes[i]) || runes[i] == '.') {
					if runes[i] == '.' {
						dots++
					}
					i++
				}
				raw := string(runes[start:i])
				if dots > 1 || raw[len(raw)-1] == '.' {
					return nil, fmt.Errorf("invalid number %q at position %d", raw, start)
				}
				val, err := strconv.ParseFloat(raw, 64)
				if err != nil {
					return nil, fmt.Errorf("invalid number %q at position %d: %w", raw, start, err)
				}
				tokens = append(tokens, Token{Kind: TokenNumber, Value: val, Raw: raw, Pos: start})
			} else if ch == '.' {
				return nil, fmt.Errorf("invalid number starting with '.' at position %d", i)
			} else {
				return nil, fmt.Errorf("unexpected character %q at position %d", ch, i)
			}
		}
	}
	tokens = append(tokens, Token{Kind: TokenEOF, Pos: len(runes)})
	return tokens, nil
}
