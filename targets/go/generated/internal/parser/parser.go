package parser

import (
	"fmt"

	"calc/internal/lexer"
)

type Node interface {
	isNode()
}

type NumberNode struct {
	Value float64
}

func (NumberNode) isNode() {}

type UnaryNode struct {
	Op      string
	Operand Node
}

func (UnaryNode) isNode() {}

type BinaryNode struct {
	Op    string
	Left  Node
	Right Node
}

func (BinaryNode) isNode() {}

type state struct {
	tokens []lexer.Token
	pos    int
}

func (s *state) peek() lexer.Token {
	return s.tokens[s.pos]
}

func (s *state) advance() lexer.Token {
	tok := s.tokens[s.pos]
	if s.pos < len(s.tokens)-1 {
		s.pos++
	}
	return tok
}

func Parse(tokens []lexer.Token) (Node, error) {
	if len(tokens) == 0 || tokens[0].Kind == lexer.TokenEOF {
		return nil, fmt.Errorf("syntax error: empty expression")
	}
	s := &state{tokens: tokens}
	node, err := s.parseAddSub()
	if err != nil {
		return nil, err
	}
	if s.peek().Kind != lexer.TokenEOF {
		return nil, fmt.Errorf("syntax error: unexpected token %q at position %d", s.peek().Raw, s.peek().Pos)
	}
	return node, nil
}

func (s *state) parseAddSub() (Node, error) {
	left, err := s.parseMulDiv()
	if err != nil {
		return nil, err
	}
	for s.peek().Kind == lexer.TokenPlus || s.peek().Kind == lexer.TokenMinus {
		op := s.advance().Raw
		right, err := s.parseMulDiv()
		if err != nil {
			return nil, err
		}
		left = BinaryNode{Op: op, Left: left, Right: right}
	}
	return left, nil
}

func (s *state) parseMulDiv() (Node, error) {
	left, err := s.parseUnary()
	if err != nil {
		return nil, err
	}
	for s.peek().Kind == lexer.TokenStar || s.peek().Kind == lexer.TokenSlash {
		op := s.advance().Raw
		right, err := s.parseUnary()
		if err != nil {
			return nil, err
		}
		left = BinaryNode{Op: op, Left: left, Right: right}
	}
	return left, nil
}

func (s *state) parseUnary() (Node, error) {
	if s.peek().Kind == lexer.TokenMinus {
		s.advance()
		operand, err := s.parseUnary()
		if err != nil {
			return nil, err
		}
		return UnaryNode{Op: "-", Operand: operand}, nil
	}
	return s.parsePrimary()
}

func (s *state) parsePrimary() (Node, error) {
	tok := s.peek()
	switch tok.Kind {
	case lexer.TokenNumber:
		s.advance()
		return NumberNode{Value: tok.Value}, nil
	case lexer.TokenLParen:
		s.advance()
		inner, err := s.parseAddSub()
		if err != nil {
			return nil, err
		}
		if s.peek().Kind != lexer.TokenRParen {
			return nil, fmt.Errorf("syntax error: missing closing ')'")
		}
		s.advance()
		return inner, nil
	default:
		return nil, fmt.Errorf("syntax error: unexpected token %q at position %d", tok.Raw, tok.Pos)
	}
}
