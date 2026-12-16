# compiler.py
import argparse
import sys

from lexer import tokenize, LexerError
from parser import Parser, ParseError
from codegen import CodeGen, CodegenError


def compile_source(source, opts=None):
    tokens = tokenize(source)
    ast = Parser(tokens).parse_program()

    # (Part 2) ??? ?????? ??????? ??? AST ??? opts

    gen = CodeGen()
    asm = gen.generate(ast)

    # (Part 2) ??? ?????? ??????? MIPS ??? opts

    return asm


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("-o", "--output", required=True)
    ap.add_argument("--opt", default="none")
    args = ap.parse_args()

    with open(args.input) as f:
        source = f.read()

    try:
        asm = compile_source(source, args.opt)
    except (LexerError, ParseError, CodegenError) as e:
        print("Error:", e)
        sys.exit(1)

    with open(args.output, "w") as f:
        f.write(asm)
    print("Wrote", args.output)


if __name__ == "__main__":
    main()