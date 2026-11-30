"""
utils.py — Funciones de utilidad
=================================
Impresión del AST como árbol de texto, tablas de texto y títulos.
"""

import dataclasses

import ast_nodes as A


def titulo(texto, ancho=70):
    print("\n" + "=" * ancho)
    print(f"  {texto}")
    print("=" * ancho)


def tabla_texto(encabezado, filas, limites=None):
    """Tabla con bordes de texto. limites = ancho máximo por columna (se recorta con '...')."""
    def corta(s, n):
        s = str(s)
        return s if n is None or len(s) <= n else s[:n - 3] + "..."
    limites = limites or [None] * len(encabezado)
    filas = [[corta(c, l) for c, l in zip(f, limites)] for f in filas]
    anchos = [max(len(str(encabezado[j])), *(len(f[j]) for f in filas)) if filas else len(str(encabezado[j]))
              for j in range(len(encabezado))]
    linea = "+" + "+".join("-" * (a + 2) for a in anchos) + "+"
    salida = [linea, "| " + " | ".join(str(h).ljust(a) for h, a in zip(encabezado, anchos)) + " |", linea]
    for f in filas:
        salida.append("| " + " | ".join(c.ljust(a) for c, a in zip(f, anchos)) + " |")
    salida.append(linea)
    return "\n".join(salida)


def _etiqueta(nodo):
    """Texto corto que identifica un nodo en el árbol."""
    n = type(nodo).__name__
    if isinstance(nodo, A.Literal):
        v = nodo.valor
        v = "NULL" if v is None else ("TRUE" if v is True else "FALSE" if v is False else repr(v))
        return f"Literal {v}"
    if isinstance(nodo, A.Columna):
        return f"Columna {nodo.tabla + '.' if nodo.tabla else ''}{nodo.nombre}"
    if isinstance(nodo, (A.Binaria, A.Unaria)):
        return f"{n} '{nodo.op}'"
    if isinstance(nodo, A.LlamadaFuncion):
        return f"Llamada {nodo.nombre}{'(*)' if nodo.estrella else ''}{' OVER' if nodo.ventana else ''}"
    if isinstance(nodo, A.TablaRef):
        return f"Tabla {nodo.nombre}{' AS ' + nodo.alias if nodo.alias else ''}"
    if isinstance(nodo, A.ItemSelect):
        return f"Columna de salida '{nodo.nombre_salida}'"
    if isinstance(nodo, A.Join):
        return f"Join {nodo.tipo}"
    for campo in ("nombre", "tabla", "op"):
        valor = getattr(nodo, campo, None)
        if isinstance(valor, str):
            return f"{n} {valor}"
    return n


_OMITIR = {"linea", "columna", "texto", "tipo", "simbolo", "columnas_salida", "agrupada"}


def arbol_ast(nodo, prefijo="", ultimo=True, raiz=True, con_tipos=False):
    """Representación del AST como árbol (├── └──)."""
    lineas = []
    conector = "" if raiz else ("└── " if ultimo else "├── ")
    etiqueta = _etiqueta(nodo)
    if con_tipos and isinstance(nodo, A.Expresion) and nodo.tipo:
        etiqueta += f"  : {nodo.tipo}"
    lineas.append(prefijo + conector + etiqueta + f"   (L{nodo.linea})" * bool(isinstance(nodo, A.Sentencia)))
    nuevo_prefijo = prefijo + ("" if raiz else ("    " if ultimo else "│   "))

    hijos = []
    for f in dataclasses.fields(nodo):
        if f.name in _OMITIR:
            continue
        valor = getattr(nodo, f.name)
        if isinstance(valor, A.Nodo):
            hijos.append((f.name, valor))
        elif isinstance(valor, list):
            elementos = []
            for v in valor:
                if isinstance(v, A.Nodo):
                    elementos.append(v)
                elif isinstance(v, tuple) and all(isinstance(x, A.Nodo) for x in v):
                    elementos.extend(v)
            if elementos:
                hijos.append((f.name, elementos))
        elif isinstance(valor, (str, int, float, bool)) and f.name not in ("nombre", "op", "valor", "tabla", "alias", "nombre_salida") \
                and valor not in (False, None, "", 0):
            hijos.append((f.name, str(valor)))
    for i, (nombre, valor) in enumerate(hijos):
        es_ultimo = i == len(hijos) - 1
        con = "└── " if es_ultimo else "├── "
        sub = nuevo_prefijo + ("    " if es_ultimo else "│   ")
        if isinstance(valor, A.Nodo):
            lineas.append(nuevo_prefijo + con + nombre + ":")
            lineas.extend(arbol_ast(valor, sub, True, False, con_tipos))
        elif isinstance(valor, list):
            lineas.append(nuevo_prefijo + con + nombre + ":")
            for j, v in enumerate(valor):
                lineas.extend(arbol_ast(v, sub, j == len(valor) - 1, False, con_tipos))
        else:
            lineas.append(nuevo_prefijo + con + f"{nombre}: {valor}")
    return lineas
