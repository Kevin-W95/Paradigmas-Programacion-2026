# c1shell.py compiler
import sys, time


class Token:
    def __init__(self, line, column, category, lexeme):
        self.line = line  # source program line number of the token
        self.column = column  # source program column in which token starts
        self.category = category  # category of the token
        self.lexeme = lexeme  # token in string form


# global variables
outfile = None  # output (i.e., asm lang program) file
source = ''  # receives entire source program
sourceindex = 0  # index into the source code in source
line = 0  # current line number
column = 0  # current column number
tokenlist = []  # list of tokens produced by tokenizer
tokenindex = -1  # index into tokens list
token = None  # current token
prevchar = '\n'  # '\n' in prevchar signals start of new line
blankline = True
symbol = []  # list of variable names
value = []
tempcount = 0  # sequence number for temp asm variables

# constants
EOF = 0  # end of file
PRINT = 1  # 'print' keyword
UNSIGNEDINT = 2  # unsigned integer
NAME = 3  # identifier that is not a keyword
ASSIGNOP = 4  # '=' assignment operator
LEFTPAREN = 5  # '('
RIGHTPAREN = 6  # ')'
PLUS = 7  # '+'
MINUS = 8  # '-'
TIMES = 9  # '*'
NEWLINE = 10  # end of line
ERROR = 11  # if not any of the above, then error
IF = 12          # 'if' keyword
GT = 13          # '>'
LT = 14          # '<'
BEGINBLOCK = 15  # '['
ENDBLOCK = 16    # ']'
STRING = 17      # string literal
CARET = 18       # '^'

# displayable names for each token category
catnames = ['EOF', 'PRINT', 'UNSIGNEDINT', 'NAME', 'ASSIGNOP',
            'LEFTPAREN', 'RIGHTPAREN', 'PLUS', 'MINUS',
            'TIMES', 'NEWLINE', 'ERROR', 'IF', 'GT', 'LT',
            'BEGINBLOCK', 'ENDBLOCK', 'STRING', 'CARET']

# keywords and their token categories
keywords = {'print': PRINT, 'if': IF}

# one-character tokens and their token categories
smalltokens = {'=': ASSIGNOP, '(': LEFTPAREN, ')': RIGHTPAREN,
               '+': PLUS, '-': MINUS, '*': TIMES, '\n': NEWLINE, '': EOF,
               '>': GT, '<': LT, '[': BEGINBLOCK, ']': ENDBLOCK, '^': CARET}


def tokenizer():
    global source, sourceindex, tokenlist, line, column, prevchar, blankline
    sourceindex = 0
    tokenlist = []
    line = 1
    column = 0
    while sourceindex < len(source):
        ch = source[sourceindex]
        if ch.isspace():
            if ch == '\n':
                tokenlist.append(Token(line, column, NEWLINE, ch))
                line += 1
                column = 0
                prevchar = '\n'
                blankline = True
            else:
                blankline = False
            sourceindex += 1
            column += 1
        elif ch in smalltokens:
            tokenlist.append(Token(line, column, smalltokens[ch], ch))
            sourceindex += 1
            column += 1
            blankline = False
        elif ch.isdigit():
            lexeme = ch
            sourceindex += 1
            column += 1
            while sourceindex < len(source) and source[sourceindex].isdigit():
                lexeme += source[sourceindex]
                sourceindex += 1
                column += 1
            tokenlist.append(Token(line, column, UNSIGNEDINT, lexeme))
            blankline = False
        elif ch.isalpha() or ch == '_':
            lexeme = ch
            sourceindex += 1
            column += 1
            while sourceindex < len(source) and (source[sourceindex].isalnum() or source[sourceindex] == '_'):
                lexeme += source[sourceindex]
                sourceindex += 1
                column += 1
            if lexeme in keywords:
                tokenlist.append(Token(line, column, keywords[lexeme], lexeme))
            else:
                tokenlist.append(Token(line, column, NAME, lexeme))
            blankline = False
        elif ch == '"':
            lexeme = ch
            sourceindex += 1
            column += 1
            while sourceindex < len(source) and source[sourceindex] != '"':
                lexeme += source[sourceindex]
                sourceindex += 1
                column += 1
            lexeme += '"'
            sourceindex += 1
            column += 1
            tokenlist.append(Token(line, column, STRING, lexeme))
            blankline = False
        else:
            tokenlist.append(Token(line, column, ERROR, ch))
            sourceindex += 1
            column += 1
            blankline = False


def advance():
    global token, tokenindex
    tokenindex += 1
    if tokenindex < len(tokenlist):
        token = tokenlist[tokenindex]
    else:
        token = Token(line, column, EOF, '')


def consume(expectedcat):
    global token
    if token.category == expectedcat:
        advance()
    else:
        raise RuntimeError(f'Expecting {catnames[expectedcat]}')


def parse():
    global token
    advance()
    program()
    if token.category != EOF:
        raise RuntimeError('Expecting end of file')


def program():
    while token.category in [NAME, PRINT, IF]:
        stmt()


def stmt():
    simplestmt()
    consume(NEWLINE)


def simplestmt():
    if token.category == NAME:
        assignmentstmt()
    elif token.category == PRINT:
        printstmt()
    elif token.category == IF:
        ifstmt()
    else:
        raise RuntimeError('Expecting statement')


def assignmentstmt():
    left = token.lexeme
    advance()
    consume(ASSIGNOP)
    expr()


def ifstmt():
    consume(IF)
    condition()
    consume(BEGINBLOCK)
    consume(NEWLINE)
    simplestmt()
    consume(NEWLINE)
    consume(ENDBLOCK)


def condition():
    if token.category in (UNSIGNEDINT, NAME):
        advance()
    else:
        raise RuntimeError('Expecting UNSIGNEDINT or NAME')

    comparator()

    if token.category in (UNSIGNEDINT, NAME):
        advance()
    else:
        raise RuntimeError('Expecting UNSIGNEDINT or NAME')


def comparator():
    if token.category in (LT, GT):
        advance()
    else:
        raise RuntimeError("Expecting '<' or '>'")


def printstmt():
    advance()
    consume(LEFTPAREN)
    expr()
    consume(RIGHTPAREN)


def expr():
    term()
    while token.category == PLUS:
        advance()
        term()


def term():
    global sign
    sign = 1
    factor()
    while token.category == TIMES:
        advance()
        sign = 1
        factor()


def factor():
    global sign
    if token.category == CARET:
        advance()
        factor()
    elif token.category == PLUS:
        advance()
        factor()
    elif token.category == MINUS:
        sign = -sign
        advance()
        factor()
    elif token.category == UNSIGNEDINT:
        advance()
    elif token.category == NAME:
        advance()
    elif token.category == LEFTPAREN:
        savesign = sign
        advance()
        expr()
        consume(RIGHTPAREN)
    else:
        raise RuntimeError('Expecting factor')


############################
# code generator functions #
############################
def cg_prolog():
    print("Generating prolog...")


def cg_epilog():
    print("Generating epilog...")


def cg_gettemp():
    global tempcount
    tempname = f"TEMP{tempcount}"
    tempcount += 1
    return tempname


def cg_assign(leftindex, rightindex):
    print(f"Assigning {rightindex} to {leftindex}")


def cg_print(index):
    print(f"Printing {index}")


def cg_add(leftindex, rightindex):
    result = cg_gettemp()
    print(f"Adding {leftindex} and {rightindex}, result in {result}")
    return result


def cg_mul(leftindex, rightindex):
    result = cg_gettemp()
    print(f"Multiplying {leftindex} and {rightindex}, result in {result}")
    return result


def cg_neg(index):
    result = cg_gettemp()
    print(f"Negating {index}, result in {result}")
    return result


####################
# start of program #
####################
def main():
    global source
    if len(sys.argv) != 3:
        print("Usage: python c1shell.py <infile> <outfile>")
        sys.exit(1)

    infile_name = sys.argv[1]
    outfile_name = sys.argv[2]

    try:
        with open(infile_name, 'r', encoding='utf-8') as infile:
            source = infile.read()
    except FileNotFoundError:
        print(f"Error: Input file '{infile_name}' was not found.")
        sys.exit(1)

    if not source.endswith('\n'):
        source += '\n'

    tokenizer()

    try:
        with open(outfile_name, 'w', encoding='utf-8') as outfile:
            outfile.write("Tokens:\n")
            for tk in tokenlist:
                lex = tk.lexeme.replace('\n', '\\n')
                outfile.write(f"Line {tk.line}, Col {tk.column}: {catnames[tk.category]} ('{lex}')\n")
            parse()
            outfile.write("\nParsing completed successfully.\n")
    except RuntimeError as err:
        with open(outfile_name, 'a', encoding='utf-8') as outfile:
            outfile.write(f"\nError: {err}\n")
        print(f"Error: {err}")
        sys.exit(1)

    print("Parsing completed successfully.")


if __name__ == "__main__":
    main()