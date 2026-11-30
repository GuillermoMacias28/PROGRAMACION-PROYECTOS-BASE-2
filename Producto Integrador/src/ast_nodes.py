"""
ast_nodes.py — Nodos del Árbol de Sintaxis Abstracta (AST)
===========================================================

El árbol de ANTLR (parse tree) conserva TODOS los tokens: paréntesis,
comas, palabras como AS o BY... El AST solo guarda lo que importa para el
significado del programa. Lo construye ast_builder.py y lo recorren:

    semantic_analyzer.py  -> valida y ANOTA el árbol (tipos, símbolos)
    codegen.py            -> genera el código intermedio (cuartetos)

Todos los nodos guardan la línea y columna donde empiezan para poder
reportar errores con ubicación exacta.
"""

from dataclasses import dataclass, field
from typing import Optional


@dataclass(kw_only=True)
class Nodo:
    linea: int = 0
    columna: int = 0


# ======================================================================
#  Expresiones
# ======================================================================

@dataclass(kw_only=True)
class Expresion(Nodo):
    # Anotación del análisis semántico: tipo SQL del resultado
    # (INT, DECIMAL, VARCHAR, BOOLEAN, DATE, NULL, ...)
    tipo: Optional[str] = field(default=None, compare=False, repr=False)


@dataclass
class Literal(Expresion):
    valor: object                    # int, float, str, bool o None (NULL)


@dataclass
class Columna(Expresion):
    tabla: Optional[str]             # alias o tabla que califica:  e.salario
    nombre: str
    # Anotación semántica: 'columna', 'variable' o 'parametro'
    simbolo: Optional[str] = field(default=None, compare=False, repr=False)


@dataclass
class Binaria(Expresion):
    op: str                          # + - * / % || = <> > < >= <= AND OR
    izq: Expresion
    der: Expresion


@dataclass
class Unaria(Expresion):
    op: str                          # '-'  o  'NOT'
    expr: Expresion


@dataclass
class Between(Expresion):
    expr: Expresion
    bajo: Expresion
    alto: Expresion
    negado: bool = False


@dataclass
class InLista(Expresion):
    expr: Expresion
    valores: list
    negado: bool = False


@dataclass
class InSubconsulta(Expresion):
    expr: Expresion
    consulta: "Select"
    negado: bool = False


@dataclass
class Like(Expresion):
    expr: Expresion
    patron: Expresion
    negado: bool = False
    insensible: bool = False         # ILIKE


@dataclass
class EsNulo(Expresion):
    expr: Expresion
    negado: bool = False             # IS NOT NULL


@dataclass
class Exists(Expresion):
    consulta: "Select"


@dataclass
class SubconsultaEscalar(Expresion):
    consulta: "Select"


@dataclass
class Case(Expresion):
    base: Optional[Expresion]        # CASE base WHEN ...  (None en CASE WHEN cond ...)
    casos: list                      # [(condicion_o_valor, resultado), ...]
    otro: Optional[Expresion]        # ELSE


@dataclass
class Ventana(Nodo):
    particion: list                  # PARTITION BY [expr]
    orden: list                      # ORDER BY [ItemOrden]


@dataclass
class LlamadaFuncion(Expresion):
    nombre: str                      # en mayúsculas
    args: list
    estrella: bool = False           # COUNT(*)
    distinto: bool = False           # COUNT(DISTINCT x)
    ventana: Optional[Ventana] = None


# ======================================================================
#  Consultas (SELECT)
# ======================================================================

@dataclass
class ItemOrden(Nodo):
    expr: Expresion
    desc: bool = False
    nulos_primero: Optional[bool] = None


@dataclass
class ItemSelect(Nodo):
    expr: Optional[Expresion]        # None = '*'
    alias: Optional[str] = None
    nombre_salida: str = "*"         # nombre de la columna en el resultado


@dataclass
class TablaRef(Nodo):
    nombre: str
    alias: Optional[str] = None


@dataclass
class TablaDerivada(Nodo):
    consulta: "Select"               # FROM (SELECT ...) AS alias
    alias: Optional[str] = None


@dataclass
class Join(Nodo):
    tipo: str                        # INNER, LEFT, RIGHT, FULL, CROSS
    izq: Nodo
    der: Nodo
    condicion: Optional[Expresion] = None


@dataclass
class Consulta(Nodo):
    """Un bloque SELECT ... FROM ... WHERE ... GROUP BY ... HAVING ..."""
    items: list
    desde: list = field(default_factory=list)     # TablaRef / TablaDerivada / Join
    where: Optional[Expresion] = None
    group_by: list = field(default_factory=list)
    having: Optional[Expresion] = None
    distinto: bool = False
    top: Optional[int] = None
    agrupada: bool = field(default=False, compare=False, repr=False)   # anotación semántica


@dataclass
class CTE(Nodo):
    nombre: str
    columnas: list
    consulta: "Select"


@dataclass
class Select(Nodo):
    """SELECT completo: WITH + consultas unidas con UNION/INTERSECT/EXCEPT + ORDER BY + LIMIT."""
    consultas: list
    operadores: list = field(default_factory=list)   # UNION, UNION_ALL, INTERSECT, EXCEPT
    ctes: list = field(default_factory=list)
    orden: list = field(default_factory=list)
    limite: Optional[int] = None
    desplazamiento: int = 0
    # Anotación semántica: columnas del resultado [(nombre, tipo)]
    columnas: list = field(default_factory=list, compare=False, repr=False)


# ======================================================================
#  Sentencias
# ======================================================================

@dataclass(kw_only=True)
class Sentencia(Nodo):
    texto: str = field(default="", compare=False, repr=False)   # SQL original (para mensajes)


@dataclass
class SentenciaSelect(Sentencia):
    consulta: Select


@dataclass
class Insert(Sentencia):
    tabla: str
    columnas: Optional[list]
    filas: list                      # [[Expresion, ...], ...]


@dataclass
class Asignacion(Nodo):
    destino: str                     # columna que recibe el valor
    expr: Expresion


@dataclass
class Update(Sentencia):
    tabla: str
    asignaciones: list
    where: Optional[Expresion] = None


@dataclass
class Delete(Sentencia):
    tabla: str
    where: Optional[Expresion] = None


@dataclass
class Declare(Sentencia):
    nombre: str
    tipo_dato: str
    valor: Optional[Expresion] = None


@dataclass
class DefColumna(Nodo):
    nombre: str
    tipo_dato: str
    no_nulo: bool = False
    pk: bool = False
    unico: bool = False
    auto: bool = False
    default: Optional[Expresion] = None
    check: Optional[Expresion] = None
    referencia: Optional[tuple] = None    # (tabla, columna o None)


@dataclass
class Restriccion(Nodo):
    tipo: str                        # PRIMARY KEY, FOREIGN KEY, UNIQUE, CHECK
    nombre: Optional[str] = None
    columnas: list = field(default_factory=list)
    tabla_ref: Optional[str] = None
    columnas_ref: list = field(default_factory=list)
    expresion: Optional[Expresion] = None


@dataclass
class CreateTable(Sentencia):
    nombre: str
    columnas: list
    restricciones: list = field(default_factory=list)


@dataclass
class CreateView(Sentencia):
    nombre: str
    consulta: Select


@dataclass
class CreateIndex(Sentencia):
    nombre: str
    tabla: str
    columnas: list
    unico: bool = False


@dataclass
class CreateObjeto(Sentencia):
    tipo_objeto: str                 # DATABASE, SCHEMA, SEQUENCE, TYPE
    nombre: str


@dataclass
class Parametro(Nodo):
    nombre: str
    tipo_dato: str


@dataclass
class CreateRutina(Sentencia):
    tipo_rutina: str                 # PROCEDURE, FUNCTION, TRIGGER
    nombre: str
    parametros: list
    tipo_retorno: Optional[str]      # solo FUNCTION
    tabla: Optional[str]             # solo TRIGGER
    cuerpo: list                     # [Sentencia]


@dataclass
class AccionAlter(Nodo):
    accion: str                      # AGREGAR_COL, AGREGAR_RESTR, ELIMINAR_COL,
                                     # ELIMINAR_RESTR, TIPO_COL, RENOMBRAR_COL
    def_columna: Optional[DefColumna] = None
    restriccion: Optional[Restriccion] = None
    nombre: Optional[str] = None
    nuevo_nombre: Optional[str] = None
    tipo_dato: Optional[str] = None


@dataclass
class Alter(Sentencia):
    tabla: str
    acciones: list


@dataclass
class Drop(Sentencia):
    tipo_objeto: str                 # TABLE, VIEW, INDEX, ...
    nombre: str
    modo: Optional[str] = None       # CASCADE / RESTRICT


@dataclass
class Truncate(Sentencia):
    tabla: str


@dataclass
class RenameTable(Sentencia):
    viejo: str
    nuevo: str


@dataclass
class Dcl(Sentencia):
    op: str                          # GRANT, REVOKE, DENY
    privilegios: list
    tabla: str
    usuarios: list


@dataclass
class Tcl(Sentencia):
    op: str                          # BEGIN, COMMIT, ROLLBACK, SAVEPOINT
    nombre: Optional[str] = None


@dataclass
class Programa(Nodo):
    sentencias: list
