# codegen.py
from ast_nodes import *


class CodegenError(Exception):
    pass


class CodeGen:
    def __init__(self):
        self.data = []        # ??? .data
        self.text = []        # ??? .text
        self.scalars = set()
        self.arrays = {}      # name -> size
        self.funcs = {}       # name -> FuncDef
        self.label_n = 0
        self.reg_n = 0        # ????? ???????? ???????

    # ---------- ????? ----------
    def emit(self, line):
        self.text.append("    " + line)

    def label(self, name):
        self.text.append(f"{name}:")

    def new_label(self, base="L"):
        self.label_n += 1
        return f"{base}{self.label_n}"

    def new_reg(self):
        # ?????? $t0..$t9 ????????? ???????? ??????? ?????
        r = f"$t{self.reg_n % 10}"
        self.reg_n += 1
        return r

    def declare_scalar(self, name, line):
        if name in self.scalars:
            raise CodegenError(f"Line {line}: variable '{name}' already declared")
        self.scalars.add(name)
        self.data.append(f"{name}: .word 0")

    def check_scalar(self, name, line):
        if name in self.arrays:
            raise CodegenError(f"Line {line}: array '{name}' used without an index")
        if name not in self.scalars:
            raise CodegenError(f"Line {line}: undeclared variable '{name}'")

    def check_array(self, name, line):
        if name not in self.arrays:
            raise CodegenError(f"Line {line}: undeclared array '{name}'")

    # ---------- ???? ?????? ----------
    def generate(self, program):
        funcs = [s for s in program.stmts if isinstance(s, FuncDef)]
        main_stmts = [s for s in program.stmts if not isinstance(s, FuncDef)]
        for f in funcs:
            self.funcs[f.name] = f

        # ??????: ???? ????????? ???????????? ???????? ???? (???? ?????? ????)
        for f in funcs:
            for p in f.params:
                self.declare_scalar(f"{f.name}_{p}", f.line)

        self.text.append(".text")
        self.text.append(".globl main")
        self.label("main")
        for s in main_stmts:
            self.stmt(s)
        self.emit("li $v0, 10")
        self.emit("syscall")

        for f in funcs:
            self.func(f)

        out = [".data"] + ["    " + d for d in self.data] + self.text
        return "\n".join(out) + "\n"

    # ---------- ?????? ----------
    def func(self, f):
        self.cur_func = f
        self.label(f"func_{f.name}")
        # ???? $ra
        self.emit("addi $sp, $sp, -4")
        self.emit("sw $ra, 0($sp)")
        for s in f.body:
            self.stmt(s)
        self.emit("lw $ra, 0($sp)")
        self.emit("addi $sp, $sp, 4")
        self.emit("jr $ra")
        self.cur_func = None

    # ---------- ????? ----------
    def stmt(self, s):
        if isinstance(s, VarDecl):
            self.declare_scalar(s.name, s.line)
            if s.init is not None:
                r = self.expr(s.init)
                self.emit(f"sw {r}, {s.name}")
        elif isinstance(s, ArrayDecl):
            if s.name in self.arrays or s.name in self.scalars:
                raise CodegenError(f"Line {s.line}: '{s.name}' already declared")
            self.arrays[s.name] = s.size
            self.data.append(f"{s.name}: .space {s.size * 4}")
        elif isinstance(s, Assign):
            self.assign(s)
        elif isinstance(s, Print):
            r = self.expr(s.expr)
            self.emit(f"move $a0, {r}")
            self.emit("li $v0, 1")
            self.emit("syscall")
            self.emit("li $a0, 10")
            self.emit("li $v0, 11")
            self.emit("syscall")
        elif isinstance(s, If):
            self.if_stmt(s)
        elif isinstance(s, While):
            self.while_stmt(s)
        elif isinstance(s, For):
            self.for_stmt(s)
        elif isinstance(s, Return):
            r = self.expr(s.expr)
            self.emit(f"move $v0, {r}")
            self.emit(f"lw $ra, 0($sp)")
            self.emit("addi $sp, $sp, 4")
            self.emit("jr $ra")
        else:
            raise CodegenError(f"unknown statement {type(s).__name__}")

    def assign(self, s):
        t = s.target
        if isinstance(t, Var):
            self.check_scalar(t.name, s.line)
            r = self.expr(s.value)
            self.emit(f"sw {r}, {t.name}")
        else:  # ArrayAccess
            self.check_array(t.name, s.line)
            idx = self.expr(t.index)
            val = self.expr(s.value)
            addr = self.new_reg()
            self.emit(f"sll {addr}, {idx}, 2")
            base = self.new_reg()
            self.emit(f"la {base}, {t.name}")
            self.emit(f"add {addr}, {addr}, {base}")
            self.emit(f"sw {val}, 0({addr})")

    def if_stmt(self, s):
        else_l = self.new_label("else")
        end_l = self.new_label("endif")
        c = self.expr(s.cond)
        self.emit(f"beq {c}, $zero, {else_l}")
        for x in s.then_body:
            self.stmt(x)
        self.emit(f"j {end_l}")
        self.label(else_l)
        for x in s.else_body:
            self.stmt(x)
        self.label(end_l)

    def while_stmt(self, s):
        start = self.new_label("while")
        end = self.new_label("endwhile")
        self.label(start)
        c = self.expr(s.cond)
        self.emit(f"beq {c}, $zero, {end}")
        for x in s.body:
            self.stmt(x)
        self.emit(f"j {start}")
        self.label(end)

    def for_stmt(self, s):
        start = self.new_label("for")
        end = self.new_label("endfor")
        self.assign(s.init)
        self.label(start)
        c = self.expr(s.cond)
        self.emit(f"beq {c}, $zero, {end}")
        for x in s.body:
            self.stmt(x)
        self.assign(s.step)
        self.emit(f"j {start}")
        self.label(end)

    # ---------- ????????: ???? ??? ?????? ???? ??? ??????? ----------
    def expr(self, e):
        if isinstance(e, Const):
            r = self.new_reg()
            self.emit(f"li {r}, {e.value}")
            return r
        if isinstance(e, Var):
            self.check_scalar(e.name, e.line)
            r = self.new_reg()
            self.emit(f"lw {r}, {e.name}")
            return r
        if isinstance(e, ArrayAccess):
            self.check_array(e.name, e.line)
            idx = self.expr(e.index)
            addr = self.new_reg()
            self.emit(f"sll {addr}, {idx}, 2")
            base = self.new_reg()
            self.emit(f"la {base}, {e.name}")
            self.emit(f"add {addr}, {addr}, {base}")
            r = self.new_reg()
            self.emit(f"lw {r}, 0({addr})")
            return r
        if isinstance(e, BinOp):
            a = self.expr(e.left)
            b = self.expr(e.right)
            r = self.new_reg()
            self.binop(e.op, r, a, b)
            return r
        if isinstance(e, Ternary):
            else_l = self.new_label("telse")
            end_l = self.new_label("tend")
            res = self.new_reg()
            c = self.expr(e.cond)
            self.emit(f"beq {c}, $zero, {else_l}")
            a = self.expr(e.then)
            self.emit(f"move {res}, {a}")
            self.emit(f"j {end_l}")
            self.label(else_l)
            b = self.expr(e.other)
            self.emit(f"move {res}, {b}")
            self.label(end_l)
            return res
        if isinstance(e, Call):
            return self.call(e)
        raise CodegenError(f"unknown expression {type(e).__name__}")

    def binop(self, op, r, a, b):
        if op == "+":
            self.emit(f"add {r}, {a}, {b}")
        elif op == "-":
            self.emit(f"sub {r}, {a}, {b}")
        elif op == "*":
            self.emit(f"mul {r}, {a}, {b}")
        elif op == "<":
            self.emit(f"slt {r}, {a}, {b}")
        elif op == ">":
            self.emit(f"slt {r}, {b}, {a}")
        elif op == "<=":
            self.emit(f"slt {r}, {b}, {a}")
            self.emit(f"xori {r}, {r}, 1")
        elif op == ">=":
            self.emit(f"slt {r}, {a}, {b}")
            self.emit(f"xori {r}, {r}, 1")
        elif op == "==":
            self.emit(f"sub {r}, {a}, {b}")
            self.emit(f"sltiu {r}, {r}, 1")
        elif op == "!=":
            self.emit(f"sub {r}, {a}, {b}")
            self.emit(f"sltu {r}, $zero, {r}")
        else:
            raise CodegenError(f"unknown operator {op}")

    def call(self, e):
        if e.name not in self.funcs:
            raise CodegenError(f"Line {e.line}: undefined function '{e.name}'")
        f = self.funcs[e.name]
        if len(e.args) != len(f.params):
            raise CodegenError(f"Line {e.line}: '{e.name}' expects {len(f.params)} arguments")
        for p, arg in zip(f.params, e.args):
            r = self.expr(arg)
            self.emit(f"sw {r}, {f.name}_{p}")
        self.emit(f"jal func_{e.name}")
        r = self.new_reg()
        self.emit(f"move {r}, $v0")
        return r