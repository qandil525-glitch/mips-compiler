# parser.py
from lexer import tokenize
from ast_nodes import *


class ParseError(Exception):
    pass


COMPARE = {"<", ">", "<=", ">=", "==", "!="}


class Parser:
    def __init__(self, tokens):
        self.toks = tokens
        self.pos = 0

    # ---------- أدوات ----------
    def peek(self, k=0):
        return self.toks[min(self.pos + k, len(self.toks) - 1)]

    def next(self):
        t = self.peek()
        self.pos += 1
        return t

    def check(self, type_):
        return self.peek().type == type_

    def match(self, type_):
        if self.check(type_):
            return self.next()
        return None

    def expect(self, type_):
        t = self.peek()
        if t.type != type_:
            raise ParseError(
                f"Line {t.line}: expected '{type_}' but found '{t.value}'")
        return self.next()

    # ---------- البرنامج ----------
    def parse_program(self):
        stmts = []
        while not self.check("EOF"):
            stmts.append(self.statement())
        return Program(stmts)

    # ---------- الجمل ----------
    def statement(self):
        t = self.peek()
        if t.type == "int":
            # دالة: int name ( ...
            if self.peek(1).type == "ID" and self.peek(2).type == "(":
                return self.func_def()
            return self.declaration()
        if t.type == "if":
            return self.if_stmt()
        if t.type == "while":
            return self.while_stmt()
        if t.type == "for":
            return self.for_stmt()
        if t.type == "print":
            return self.print_stmt()
        if t.type == "return":
            return self.return_stmt()
        if t.type == "{":
            raise ParseError(f"Line {t.line}: unexpected '{{'")
        stmt = self.assignment()
        self.expect(";")
        return stmt

    def block(self):
        self.expect("{")
        body = []
        while not self.check("}"):
            if self.check("EOF"):
                raise ParseError(f"Line {self.peek().line}: missing '}}'")
            body.append(self.statement())
        self.expect("}")
        return body

    def body_or_single(self):
        if self.check("{"):
            return self.block()
        return [self.statement()]

    def declaration(self):
        self.expect("int")
        name = self.expect("ID")
        if self.match("["):
            size = self.expect("NUM")
            self.expect("]")
            self.expect(";")
            return ArrayDecl(name.value, size.value, name.line)
        init = None
        if self.match("="):
            init = self.expression()
        self.expect(";")
        return VarDecl(name.value, init, name.line)

    def func_def(self):
        self.expect("int")
        name = self.expect("ID")
        self.expect("(")
        params = []
        if not self.check(")"):
            while True:
                self.expect("int")
                params.append(self.expect("ID").value)
                if not self.match(","):
                    break
        self.expect(")")
        body = self.block()
        return FuncDef(name.value, params, body, name.line)

    def assignment(self):
        # x = expr   أو   a[i] = expr   (بدون ;)
        name = self.expect("ID")
        if self.match("["):
            index = self.expression()
            self.expect("]")
            target = ArrayAccess(name.value, index, name.line)
        else:
            target = Var(name.value, name.line)
        self.expect("=")
        value = self.expression()
        return Assign(target, value, name.line)

    def if_stmt(self):
        self.expect("if")
        self.expect("(")
        cond = self.expression()
        self.expect(")")
        then_body = self.body_or_single()
        else_body = []
        if self.match("else"):
            else_body = self.body_or_single()
        return If(cond, then_body, else_body)

    def while_stmt(self):
        self.expect("while")
        self.expect("(")
        cond = self.expression()
        self.expect(")")
        return While(cond, self.body_or_single())

    def for_stmt(self):
        self.expect("for")
        self.expect("(")
        init = self.assignment()
        self.expect(";")
        cond = self.expression()
        self.expect(";")
        step = self.assignment()
        self.expect(")")
        return For(init, cond, step, self.body_or_single())

    def print_stmt(self):
        self.expect("print")
        self.expect("(")
        e = self.expression()
        self.expect(")")
        self.expect(";")
        return Print(e)

    def return_stmt(self):
        self.expect("return")
        e = self.expression()
        self.expect(";")
        return Return(e)

    # ---------- التعابير (الأولوية من الأقل للأعلى) ----------
    def expression(self):
        return self.ternary()

    def ternary(self):
        cond = self.comparison()
        if self.match("?"):
            a = self.expression()
            self.expect(":")
            b = self.expression()
            return Ternary(cond, a, b)
        return cond

    def comparison(self):
        left = self.additive()
        while self.peek().type in COMPARE:
            op = self.next().type
            right = self.additive()
            left = BinOp(op, left, right)
        return left

    def additive(self):
        left = self.term()
        while self.peek().type in ("+", "-"):
            op = self.next().type
            right = self.term()
            left = BinOp(op, left, right)
        return left

    def term(self):
        left = self.factor()
        while self.check("*"):
            self.next()
            right = self.factor()
            left = BinOp("*", left, right)
        return left

    def factor(self):
        t = self.peek()
        if t.type == "NUM":
            self.next()
            return Const(t.value)
        if t.type == "-":
            self.next()
            return BinOp("-", Const(0), self.factor())
        if t.type == "(":
            self.next()
            e = self.expression()
            self.expect(")")
            return e
        if t.type == "ID":
            self.next()
            if self.match("["):
                index = self.expression()
                self.expect("]")
                return ArrayAccess(t.value, index, t.line)
            if self.match("("):
                args = []
                if not self.check(")"):
                    while True:
                        args.append(self.expression())
                        if not self.match(","):
                            break
                self.expect(")")
                return Call(t.value, args, t.line)
            return Var(t.value, t.line)
        raise ParseError(f"Line {t.line}: unexpected '{t.value}'")


def parse(source):
    return Parser(tokenize(source)).parse_program()


def dump(node, indent=0):
    pad = "  " * indent
    if isinstance(node, list):
        for n in node:
            dump(n, indent)
    elif isinstance(node, Node):
        print(f"{pad}{type(node).__name__}")
        for k, v in vars(node).items():
            if k == "line":
                continue
            if isinstance(v, (Node, list)):
                print(f"{pad}  {k}:")
                dump(v, indent + 2)
            else:
                print(f"{pad}  {k}: {v!r}")


if __name__ == "__main__":
    import sys
    with open(sys.argv[1]) as f:
        dump(parse(f.read()))