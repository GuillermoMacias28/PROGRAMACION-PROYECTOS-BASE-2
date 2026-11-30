"""
lexer.py — FASE 1: Análisis léxico
===================================

Envuelve al lexer generado por ANTLR a partir de grammar/SQL.g4
(generated/SQLLexer.py). Convierte el texto fuente en una lista de
tokens (ver tokens.py) y reporta los errores léxicos:

    - símbolos que no pertenecen al lenguaje  (token ERROR_LEXICO)
    - errores de reconocimiento del propio ANTLR (p. ej. cadena sin cerrar)
"""

from antlr4 import CommonTokenStream, InputStream
from antlr4.error.ErrorListener import ErrorListener

from SQLLexer import SQLLexer
from tokens import IGNORADOS, NOMBRES, Token, categoria


class _EscuchaLexico(ErrorListener):
    def __init__(self, reporter):
        super().__init__()
        self.reporter = reporter

    def syntaxError(self, recognizer, offendingSymbol, line, column, msg, e):
        texto = msg.split("at:", 1)[-1].strip() if "at:" in msg else msg
        self.reporter.reportar("LEXICO", line, column + 1, f"símbolo no reconocido {texto}")


def analizar_lexico(fuente, reporter):
    """
    Regresa (tokens, flujo):
        tokens -> lista de Token visibles (sin espacios ni comentarios)
        flujo  -> CommonTokenStream que recibe el parser
    """
    lexer = SQLLexer(InputStream(fuente))
    lexer.removeErrorListeners()
    lexer.addErrorListener(_EscuchaLexico(reporter))
    flujo = CommonTokenStream(lexer)
    flujo.fill()

    tokens = []
    for t in flujo.tokens:
        nombre = NOMBRES.get(t.type, f"TIPO_{t.type}")
        if nombre == "ERROR_LEXICO":
            reporter.reportar("LEXICO", t.line, t.column + 1, f"símbolo no reconocido '{t.text}'")
            continue
        if nombre in IGNORADOS or t.channel != 0:
            continue
        tokens.append(Token(nombre, categoria(nombre), t.text, t.line, t.column + 1))
    flujo.seek(0)
    return tokens, flujo


def imprimir_tokens(tokens):
    """Lista de tokens con el mismo formato que el analizador léxico del semestre anterior."""
    for i, t in enumerate(tokens, 1):
        print(f"  {i}: ({t.tipo}, \"{t.valor}\")  [{t.categoria}]  L{t.linea}:C{t.columna}")
