package main

import (
	"fmt"
	"os"

	"calc/internal/eval"
	"calc/internal/lexer"
	"calc/internal/parser"
)

func main() {
	if len(os.Args) != 2 {
		fmt.Fprintln(os.Stderr, "usage error: expected exactly one expression argument")
		os.Exit(1)
	}
	tokens, err := lexer.Tokenize(os.Args[1])
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	ast, err := parser.Parse(tokens)
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	val, err := eval.Eval(ast)
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	fmt.Println(eval.FormatResult(val))
}
