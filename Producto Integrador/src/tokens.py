"""
tokens.py — Diccionario de tokens (semestre anterior, reorganizado)
====================================================================

Define la estructura Token y clasifica cada tipo de token que produce el
lexer generado por ANTLR (generated/SQLLexer.py) en una categoría:

    PALABRA_RESERVADA  SELECT, FROM, WHERE, CREATE, ...
    TIPO_DATO          INT, VARCHAR, DECIMAL, BOOLEAN, ...
    FUNCION            COUNT, SUM, UPPER, COALESCE, ...
    IDENTIFICADOR      empleados, salario, "nombre con espacios"
    NUMERO_ENTERO      0, 42, 1024
    NUMERO_DECIMAL     3.14, 0.5
    CADENA             'Ana', 'Ventas'
    OPERADOR           + - * / % || = <> != > < >= <=
    DELIMITADOR        ; , . ( )
"""

from dataclasses import dataclass

from SQLLexer import SQLLexer


@dataclass
class Token:
    tipo: str        # nombre del token en la gramática (SELECT, IDENTIFICADOR, PUNTO_COMA, ...)
    categoria: str   # categoría del diccionario (PALABRA_RESERVADA, OPERADOR, ...)
    valor: str       # lexema tal como aparece en el archivo
    linea: int
    columna: int     # empezando en 1


# Nombre simbólico de cada tipo de token (índice = número de tipo en ANTLR)
NOMBRES = {i: n for i, n in enumerate(SQLLexer.symbolicNames)}
NOMBRES[-1] = "EOF"

OPERADORES = {
    "SUMA": "+", "RESTA": "-", "MULT": "*", "DIV": "/", "MODULO": "%", "CONCAT_OP": "||",
    "IGUAL": "=", "DIFERENTE": "<>", "MAYOR": ">", "MENOR": "<",
    "MAYOR_IGUAL": ">=", "MENOR_IGUAL": "<=",
}
DELIMITADORES = {"PUNTO_COMA": ";", "COMA": ",", "PUNTO": ".", "PAREN_IZQ": "(", "PAREN_DER": ")"}

# Palabras reservadas cuyo nombre de token no coincide con la palabra
PALABRAS_ESPECIALES = {"NULL_KW": "NULL", "END_KW": "END", "IF_KW": "IF", "IN_KW": "IN",
                       "AND_KW": "AND", "OR_KW": "OR"}

# Tokens que el lexer reconoce pero que no llegan al parser
IGNORADOS = {"COMENTARIO_LINEA", "COMENTARIO_BLOQUE", "ESPACIO", "NUEVA_LINEA", "EOF"}


def categoria(nombre):
    """Categoría del diccionario para un nombre de token."""
    if nombre in OPERADORES:
        return "OPERADOR"
    if nombre in DELIMITADORES:
        return "DELIMITADOR"
    if nombre.startswith("T_"):
        return "TIPO_DATO"
    if nombre.startswith("F_"):
        return "FUNCION"
    if nombre in ("IDENTIFICADOR", "IDENTIFICADOR_QUOTED"):
        return "IDENTIFICADOR"
    if nombre == "NUMERO_ENTERO":
        return "NUMERO_ENTERO"
    if nombre == "NUMERO_DECIMAL":
        return "NUMERO_DECIMAL"
    if nombre == "CADENA_TEXTO":
        return "CADENA"
    if nombre in IGNORADOS:
        return "IGNORADO"
    if nombre == "ERROR_LEXICO":
        return "ERROR"
    return "PALABRA_RESERVADA"


def lexema(nombre):
    """Cómo se escribe un token en SQL (para los mensajes de error en español)."""
    if nombre in OPERADORES:
        return OPERADORES[nombre]
    if nombre in DELIMITADORES:
        return DELIMITADORES[nombre]
    if nombre in PALABRAS_ESPECIALES:
        return PALABRAS_ESPECIALES[nombre]
    if nombre.startswith("T_") or nombre.startswith("F_"):
        return nombre[2:]
    return {"IDENTIFICADOR": "un identificador", "IDENTIFICADOR_QUOTED": "un identificador",
            "NUMERO_ENTERO": "un número entero", "NUMERO_DECIMAL": "un número decimal",
            "CADENA_TEXTO": "una cadena", "EOF": "fin de archivo"}.get(nombre, nombre)


def resumen_categorias():
    """Tabla categoría -> lista de lexemas (se usa en la documentación)."""
    tabla = {}
    for i, nombre in NOMBRES.items():
        if i <= 0:
            continue
        cat = categoria(nombre)
        if cat in ("IGNORADO", "ERROR"):
            continue
        tabla.setdefault(cat, []).append(lexema(nombre))
    return tabla
