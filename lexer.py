# lexer.py
KEYWORDS = {"int", "if", "else", "while", "for", "print", "return"}
TWO_CHAR = {"<=", ">=", "==", "!="}
ONE_CHAR = set("+-*=<>?:(){}[];,")


class LexerError(Exception):
    pass


class Token:
    def __init__(self, type_, value, line):
        self.type = type_
        self.value = value
        self.line = line

    def __repr__(self):
        return f"Token({self.type}, {self.value!r}, line {self.line})"


def tokenize(source):
    tokens = []
    i, line, n = 0, 1, len(source)

    while i < n:
        c = source[i]

        if c == "\n":
            line += 1
            i += 1
        elif c in " \t\r":
            i += 1
        elif source.startswith("//", i):
            while i < n and source[i] != "\n":
                i += 1
        elif c.isdigit():
            j = i
            while j < n and source[j].isdigit():
                j += 1
            tokens.append(Token("NUM", int(source[i:j]), line))
            i = j
        elif c.isalpha() or c == "_":
            j = i
            while j < n and (source[j].isalnum() or source[j] == "_"):
                j += 1
            word = source[i:j]
            if word in KEYWORDS:
                tokens.append(Token(word, word, line))
            else:
                tokens.append(Token("ID", word, line))
            i = j
        elif source[i:i + 2] in TWO_CHAR:
            tokens.append(Token(source[i:i + 2], source[i:i + 2], line))
            i += 2
        elif c in ONE_CHAR:
            tokens.append(Token(c, c, line))
            i += 1
        else:
            raise LexerError(f"Line {line}: unexpected character '{c}'")

    tokens.append(Token("EOF", "", line))
    return tokens


if __name__ == "__main__":
    import sys
    with open(sys.argv[1]) as f:
        for tok in tokenize(f.read()):
            print(tok)