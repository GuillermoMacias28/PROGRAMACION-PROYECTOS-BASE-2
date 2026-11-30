"""
errors.py — Manejo unificado de errores
========================================

Todas las fases del compilador reportan sus errores en un mismo
formato, con la fase, la línea, la columna y una descripción:

    [LEXICO]     Línea 3, Columna 15: símbolo no reconocido '@'
    [PARSER]     Línea 5, Columna 12: falta ')' antes de 'FROM'
    [SEMANTICO]  Línea 8, Columna 3: la columna 'x' no está declarada
    [EJECUCION]  Línea 10: división entre cero

El ErrorReporter acumula los errores de una fase (no se detiene en el
primero) para mostrar todos juntos antes de abortar la compilación.
"""

from dataclasses import dataclass, field


FASES = {
    "LEXICO": "Léxico",
    "PARSER": "Sintáctico",
    "SEMANTICO": "Semántico",
    "EJECUCION": "Ejecución",
}


@dataclass
class CompilerError:
    fase: str          # "LEXICO", "PARSER", "SEMANTICO", "EJECUCION"
    linea: int
    columna: int       # 1 = primera columna; 0 = sin columna
    mensaje: str

    def __str__(self):
        if self.columna:
            return f"[{self.fase}] Línea {self.linea}, Columna {self.columna}: {self.mensaje}"
        return f"[{self.fase}] Línea {self.linea}: {self.mensaje}"


@dataclass
class ErrorReporter:
    errores: list = field(default_factory=list)

    def reportar(self, fase, linea, columna, mensaje):
        error = CompilerError(fase, linea, columna, mensaje)
        # No repetir exactamente el mismo error (p. ej. por recuperación del parser)
        if not any(str(e) == str(error) for e in self.errores):
            self.errores.append(error)
        return error

    def hay_errores(self, fase=None):
        return any(fase is None or e.fase == fase for e in self.errores)

    def de_fase(self, fase):
        return [e for e in self.errores if e.fase == fase]

    def imprimir(self, fase=None):
        for e in sorted(self.errores, key=lambda e: (e.linea, e.columna)):
            if fase is None or e.fase == fase:
                print(f"  {e}")

    def __len__(self):
        return len(self.errores)


class ErrorSemantico(Exception):
    """Se lanza dentro del analizador semántico y se convierte en un CompilerError."""

    def __init__(self, nodo, mensaje):
        super().__init__(mensaje)
        self.linea = getattr(nodo, "linea", 0) or 0
        self.columna = getattr(nodo, "columna", 0) or 0
        self.mensaje = mensaje


class ErrorEjecucion(Exception):
    """Error en tiempo de ejecución del programa Python generado (división entre cero,
    llave primaria duplicada, tabla inexistente al ejecutar, etc.)."""
