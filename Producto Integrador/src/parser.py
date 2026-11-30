"""
parser.py — FASE 2: Análisis sintáctico
========================================

Usa el parser LL(*) generado por ANTLR (generated/SQLParser.py) para
validar la estructura gramatical y obtener el árbol de análisis
(parse tree). Después ast_builder.py lo convierte en el AST.

Manejo de errores:
  * EstrategiaErrores redacta los mensajes en español con línea y columna
    ("falta ')' antes de 'FROM'", "se encontró 'WHERE' pero se esperaba...").
  * Recuperación: se conserva la estrategia de ANTLR (inserción/eliminación
    de un token y sincronización con el conjunto FOLLOW). Después de un
    error el parser sigue analizando, así que se reportan TODOS los errores
    del archivo y no solo el primero.
  * Además se exige ';' al final de cada sentencia (en la gramática es
    opcional para compatibilidad con la fase léxica anterior).
"""

from antlr4.error.ErrorListener import ErrorListener
from antlr4.error.ErrorStrategy import DefaultErrorStrategy
from antlr4.Token import Token as TokenAntlr

from SQLParser import SQLParser
from tokens import NOMBRES, lexema


def _texto(token):
    if token is None or token.type == TokenAntlr.EOF:
        return "fin de archivo"
    if token.text.startswith("'"):
        return token.text          # una cadena ya viene entre comillas
    return f"'{token.text}'"


def _esperados(recognizer, conjunto):
    nombres = []
    if conjunto is not None:
        for intervalo in conjunto.intervals:
            for tipo in range(intervalo.start, intervalo.stop):
                n = lexema(NOMBRES.get(tipo, str(tipo)))
                if n not in nombres:
                    nombres.append(n)
    if "un identificador" in nombres and "un número entero" in nombres:
        return "una expresión (columna, número, cadena o función)"
    nombres = [f"'{n}'" if not n.startswith(("un ", "una ", "fin")) else n for n in nombres]
    if not nombres:
        return "otra cosa"
    if len(nombres) > 6:
        return "una palabra reservada, expresión o símbolo válido en esa posición"
    if len(nombres) == 1:
        return nombres[0]
    return ", ".join(nombres[:-1]) + " o " + nombres[-1]


class EstrategiaErrores(DefaultErrorStrategy):
    """Misma recuperación que ANTLR, con mensajes en español."""

    def reportNoViableAlternative(self, recognizer, e):
        tokens = recognizer.getTokenStream()
        if e.startToken.type == TokenAntlr.EOF:
            entrada = "fin de archivo"
        else:
            entrada = tokens.getText(e.startToken, e.offendingToken)
        mensaje = f"estructura no válida cerca de '{entrada}'" if entrada != "fin de archivo" \
            else "la sentencia termina antes de tiempo"
        recognizer.notifyErrorListeners(mensaje, e.offendingToken, e)

    def reportInputMismatch(self, recognizer, e):
        mensaje = (f"se encontró {_texto(e.offendingToken)} pero se esperaba "
                   f"{_esperados(recognizer, e.getExpectedTokens())}")
        recognizer.notifyErrorListeners(mensaje, e.offendingToken, e)

    def reportFailedPredicate(self, recognizer, e):
        recognizer.notifyErrorListeners(f"condición no válida: {e.message}", e.offendingToken, e)

    def reportUnwantedToken(self, recognizer):
        if self.inErrorRecoveryMode(recognizer):
            return
        self.beginErrorCondition(recognizer)
        t = recognizer.getCurrentToken()
        mensaje = (f"{_texto(t)} está de más o fuera de lugar; se esperaba "
                   f"{_esperados(recognizer, self.getExpectedTokens(recognizer))}")
        recognizer.notifyErrorListeners(mensaje, t, None)

    def reportMissingToken(self, recognizer):
        if self.inErrorRecoveryMode(recognizer):
            return
        self.beginErrorCondition(recognizer)
        t = recognizer.getCurrentToken()
        mensaje = f"falta {_esperados(recognizer, self.getExpectedTokens(recognizer))} antes de {_texto(t)}"
        recognizer.notifyErrorListeners(mensaje, t, None)


class _EscuchaSintactico(ErrorListener):
    def __init__(self, reporter):
        super().__init__()
        self.reporter = reporter
        self.posiciones = []      # índices de token donde hubo error

    def syntaxError(self, recognizer, offendingSymbol, line, column, msg, e):
        if offendingSymbol is not None:
            self.posiciones.append(offendingSymbol.tokenIndex)
            if offendingSymbol.type == SQLParser.ERROR_LEXICO:
                return          # ya se reportó en la fase léxica
        self.reporter.reportar("PARSER", line, column + 1, msg)


def analizar_sintactico(flujo, reporter):
    """Regresa el árbol de análisis de ANTLR (contexto 'programa')."""
    parser = SQLParser(flujo)
    parser.removeErrorListeners()
    escucha = _EscuchaSintactico(reporter)
    parser.addErrorListener(escucha)
    parser._errHandler = EstrategiaErrores()
    arbol = parser.programa()
    _verificar_punto_y_coma(arbol, flujo, escucha, reporter)
    return arbol


def _verificar_punto_y_coma(arbol, flujo, escucha, reporter):
    """Cada sentencia (también las que van dentro de BEGIN ... END) debe terminar en ';'."""
    pendientes = [arbol]
    while pendientes:
        nodo = pendientes.pop()
        if isinstance(nodo, SQLParser.SentenciaContext):
            if nodo.PUNTO_COMA() is None and nodo.stop is not None and nodo.start is not None:
                inicio, fin = nodo.start.tokenIndex, nodo.stop.tokenIndex
                ya_reportado = any(inicio <= p <= fin + 1 for p in escucha.posiciones)
                if not ya_reportado and nodo.exception is None:
                    ultimo = nodo.stop
                    siguiente = flujo.get(fin + 1) if fin + 1 < len(flujo.tokens) else None
                    while siguiente is not None and siguiente.channel != 0:
                        siguiente = flujo.get(siguiente.tokenIndex + 1)
                    antes = "" if siguiente is None or siguiente.type == TokenAntlr.EOF \
                        else f" antes de '{siguiente.text}'"
                    reporter.reportar("PARSER", ultimo.line, ultimo.column + len(ultimo.text) + 1,
                                      f"falta ';' al final de la sentencia{antes}")
        for i in range(getattr(nodo, "getChildCount", lambda: 0)()):
            hijo = nodo.getChild(i)
            if hasattr(hijo, "getChildCount"):
                pendientes.append(hijo)
