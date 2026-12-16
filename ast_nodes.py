# ast_nodes.py
class Node:
    pass


class Program(Node):
    def __init__(self, stmts):
        self.stmts = stmts


class VarDecl(Node):                 # int x = 3;  ??  int x;
    def __init__(self, name, init, line):
        self.name, self.init, self.line = name, init, line


class ArrayDecl(Node):               # int a[5];
    def __init__(self, name, size, line):
        self.name, self.size, self.line = name, size, line


class Assign(Node):                  # x = expr;  ??  a[i] = expr;
    def __init__(self, target, value, line):
        self.target, self.value, self.line = target, value, line


class Var(Node):
    def __init__(self, name, line):
        self.name, self.line = name, line


class Const(Node):
    def __init__(self, value):
        self.value = value


class ArrayAccess(Node):             # a[i]
    def __init__(self, name, index, line):
        self.name, self.index, self.line = name, index, line


class BinOp(Node):                   # + - * < > <= >= == !=
    def __init__(self, op, left, right):
        self.op, self.left, self.right = op, left, right


class Ternary(Node):                 # (c) ? a : b
    def __init__(self, cond, then, other):
        self.cond, self.then, self.other = cond, then, other


class If(Node):
    def __init__(self, cond, then_body, else_body):
        self.cond, self.then_body, self.else_body = cond, then_body, else_body


class While(Node):
    def __init__(self, cond, body):
        self.cond, self.body = cond, body


class For(Node):
    def __init__(self, init, cond, step, body):
        self.init, self.cond, self.step, self.body = init, cond, step, body


class Print(Node):
    def __init__(self, expr):
        self.expr = expr


class Return(Node):
    def __init__(self, expr):
        self.expr = expr


class Call(Node):                    # f(a, b)
    def __init__(self, name, args, line):
        self.name, self.args, self.line = name, args, line


class FuncDef(Node):                 # int f(int a) { ... }
    def __init__(self, name, params, body, line):
        self.name, self.params, self.body, self.line = name, params, body, line