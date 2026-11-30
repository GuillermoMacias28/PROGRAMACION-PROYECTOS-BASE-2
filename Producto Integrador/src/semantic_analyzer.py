"""
semantic_analyzer.py — FASE 3: Análisis semántico
==================================================

Recorre el AST, construye la tabla de símbolos y verifica que el programa
tenga sentido (no solo que esté bien escrito). Al terminar el AST queda
ANOTADO: cada expresión tiene su tipo (nodo.tipo) y cada columna sabe a qué
símbolo se refiere (nodo.simbolo).

Validaciones (cada error se reporta con línea y columna y el análisis
continúa para encontrar todos los errores del archivo):

  Declaraciones y alcance
    - tabla, vista, columna, alias o variable no declarada
    - columna ambigua (existe en dos tablas del FROM)
    - redeclaración de variable en el mismo alcance; tabla/vista/rutina repetida
    - variables locales (parámetros y DECLARE dentro de FUNCTION/PROCEDURE)
      no son visibles fuera de su rutina
  Funciones
    - función no declarada, número y tipo de argumentos
    - asignación a una función (INSERT INTO f / UPDATE ... SET f = ...)
    - el SELECT final de una FUNCTION debe regresar su tipo declarado
    - uso de agregados (COUNT, SUM...) donde no se permiten (WHERE, GROUP BY...)
    - columnas en el SELECT que no están en GROUP BY ni en un agregado
  Tipos
    - operaciones aritméticas solo entre números (INT + VARCHAR es error)
    - comparaciones entre tipos compatibles; AND/OR/NOT/WHERE/ON/HAVING booleanos
    - INSERT/UPDATE/DECLARE: el valor debe ser compatible con el tipo destino,
      respetar NOT NULL y la longitud de VARCHAR(n)
    - UNION/INTERSECT/EXCEPT con el mismo número de columnas y tipos compatibles
"""

import dataclasses
from dataclasses import dataclass, field

import ast_nodes as A
from symbol_table import InfoColumna, Simbolo, TablaSimbolos

DESCONOCIDO = "?"     # tipo de una expresión que ya tuvo error (evita errores en cascada)

AGREGADOS = {"COUNT", "SUM", "AVG", "MAX", "MIN"}
DE_VENTANA = {"ROW_NUMBER", "RANK", "DENSE_RANK"}
NOMBRE_CATEGORIA = {"FUNCION": "función", "PROCEDIMIENTO": "procedimiento", "TRIGGER": "trigger"}

# nombre: (mínimo de args, máximo de args, categorías esperadas, tipo de retorno)
#   categorías: "TEXTO", "NUM", "ENTERO", None = cualquiera; retorno "=1" = tipo del 1er argumento
FUNCIONES = {
    "UPPER": (1, 1, ["TEXTO"], "VARCHAR"),
    "LOWER": (1, 1, ["TEXTO"], "VARCHAR"),
    "TRIM": (1, 1, ["TEXTO"], "VARCHAR"),
    "LENGTH": (1, 1, ["TEXTO"], "INT"),
    "SUBSTR": (2, 3, ["TEXTO", "ENTERO", "ENTERO"], "VARCHAR"),
    "CONCAT": (1, None, None, "VARCHAR"),
    "ROUND": (1, 2, ["NUM", "ENTERO"], "DECIMAL"),
    "ABS": (1, 1, ["NUM"], "=1"),
    "FLOOR": (1, 1, ["NUM"], "INT"),
    "CEIL": (1, 1, ["NUM"], "INT"),
    "COALESCE": (1, None, None, "=1"),
    "NULLIF": (2, 2, None, "=1"),
    "NOW": (0, 0, [], "DATETIME"),
    "CAST": (1, 2, None, "=1"),
}


# ======================================================================
#  Sistema de tipos
# ======================================================================

def base(tipo):
    return tipo.split("(")[0].upper() if tipo else tipo


def categoria(tipo):
    if tipo is None or tipo == "NULL":
        return "NULL"
    if tipo == DESCONOCIDO:
        return DESCONOCIDO
    b = base(tipo)
    if b in ("INT", "BIGINT", "SMALLINT"):
        return "ENTERO"
    if b in ("FLOAT", "DOUBLE", "NUMERIC", "DECIMAL", "MONEY"):
        return "DECIMAL"
    if b in ("CHAR", "VARCHAR", "NVARCHAR", "TEXT", "UUID", "JSON", "XML"):
        return "TEXTO"
    if b == "BOOLEAN":
        return "BOOLEANO"
    if b in ("DATE", "TIME", "DATETIME", "TIMESTAMP"):
        return "FECHA"
    if b == "BLOB":
        return "BINARIO"
    return DESCONOCIDO


def es_numerico(t):
    return categoria(t) in ("ENTERO", "DECIMAL", "NULL", DESCONOCIDO)


def es_texto(t):
    return categoria(t) in ("TEXTO", "FECHA", "NULL", DESCONOCIDO)


def es_booleano(t):
    return categoria(t) in ("BOOLEANO", "NULL", DESCONOCIDO)


def compatibles(a, b):
    """¿Se pueden comparar / asignar valores de estos dos tipos?"""
    ca, cb = categoria(a), categoria(b)
    if "NULL" in (ca, cb) or DESCONOCIDO in (ca, cb) or ca == cb:
        return True
    grupos = [{"ENTERO", "DECIMAL"}, {"TEXTO", "FECHA"}]
    return any(ca in g and cb in g for g in grupos)


def nombre_tipo(t):
    if t is None or t == "NULL":
        return "NULL"
    return base(t) if t != DESCONOCIDO else "desconocido"


def tipo_literal(valor):
    if valor is None:
        return "NULL"
    if isinstance(valor, bool):
        return "BOOLEAN"
    if isinstance(valor, int):
        return "INT"
    if isinstance(valor, float):
        return "DECIMAL"
    return "VARCHAR"


def unir_tipos(a, b):
    """Tipo resultante al combinar dos ramas (CASE, COALESCE, UNION)."""
    if categoria(a) in ("NULL", DESCONOCIDO):
        return b
    if categoria(b) in ("NULL", DESCONOCIDO):
        return a
    if {categoria(a), categoria(b)} == {"ENTERO", "DECIMAL"}:
        return "DECIMAL"
    return a


def longitud_maxima(tipo):
    if tipo and base(tipo) in ("CHAR", "VARCHAR", "NVARCHAR") and "(" in tipo:
        return int(tipo.split("(")[1].split(")")[0].split(",")[0])
    return None


# ======================================================================
#  Marcos de consulta: qué relaciones son visibles en cada SELECT
# ======================================================================

@dataclass
class RelVisible:
    alias: str                    # nombre con el que se referencia (minúsculas)
    nombre: str                   # nombre real (tabla, vista, CTE o "subconsulta")
    columnas: dict                # minúsculas -> InfoColumna
    desconocida: bool = False     # la tabla no existe: no reportar cada columna


@dataclass
class Marco:
    relaciones: list = field(default_factory=list)
    salida: dict = field(default_factory=dict)      # alias de salida -> tipo (para ORDER BY)


def _clave(e):
    """Forma canónica de una expresión (sin posiciones) para comparar con GROUP BY."""
    if isinstance(e, A.Columna):
        origen = getattr(e, "origen", None)
        return ("col",) + tuple(origen[1:]) if origen else ("var", e.nombre.lower())
    if dataclasses.is_dataclass(e):
        return (type(e).__name__,) + tuple(
            _clave(getattr(e, f.name)) for f in dataclasses.fields(e)
            if f.name not in ("linea", "columna", "tipo", "simbolo"))
    if isinstance(e, (list, tuple)):
        return tuple(_clave(x) for x in e)
    return e


def _contiene_agregado(e):
    """¿La expresión usa COUNT/SUM/... sin OVER? (no entra en subconsultas)"""
    if isinstance(e, A.LlamadaFuncion) and e.nombre in AGREGADOS and e.ventana is None:
        return True
    if isinstance(e, (A.Select, A.Consulta)):
        return False
    if dataclasses.is_dataclass(e):
        return any(_contiene_agregado(getattr(e, f.name)) for f in dataclasses.fields(e))
    if isinstance(e, (list, tuple)):
        return any(_contiene_agregado(x) for x in e)
    return False


# ======================================================================
#  Analizador
# ======================================================================

class AnalizadorSemantico:

    def __init__(self, reporter):
        self.reporter = reporter
        self.tabla = TablaSimbolos()
        self.marcos = []              # pila de Marco (consultas anidadas / correlacionadas)
        self.ctes = []                # pila de {nombre: Simbolo}
        self.prohibido = None         # cláusula donde no se permiten agregados
        self.rutina = None            # Simbolo de la FUNCTION/PROCEDURE que se analiza
        self.transacciones = []       # pila de (nombre_savepoint, respaldo del catálogo)

    # ------------------------------------------------------------------

    def error(self, nodo, mensaje):
        self.reporter.reportar("SEMANTICO", getattr(nodo, "linea", 0), getattr(nodo, "columna", 0), mensaje)
        return DESCONOCIDO

    def analizar(self, programa):
        for s in programa.sentencias:
            self.sentencia(s)
        return programa

    def sentencia(self, s):
        self.marcos, self.ctes, self.prohibido = [], [], None
        metodo = getattr(self, "s_" + type(s).__name__, None)
        if metodo:
            metodo(s)

    # ==================================================================
    #  Sentencias
    # ==================================================================

    def s_SentenciaSelect(self, s):
        self.select(s.consulta)

    # ---------------- DDL ----------------

    def s_CreateTable(self, s):
        if self.tabla.buscar_relacion(s.nombre):
            self.error(s, f"la tabla '{s.nombre}' ya existe")
            return                    # se conserva la definición original
        if self.tabla.buscar_rutina(s.nombre):
            self.error(s, f"'{s.nombre}' ya está declarado como {NOMBRE_CATEGORIA[self.tabla.buscar_rutina(s.nombre).categoria]}")
            return
        simbolo = Simbolo(s.nombre, "TABLA", alcance="global", linea=s.linea)
        for c in s.columnas:
            clave = c.nombre.lower()
            if clave in simbolo.columnas:
                self.error(c, f"la columna '{c.nombre}' está repetida en la tabla '{s.nombre}'")
                continue
            simbolo.columnas[clave] = InfoColumna(c.nombre, c.tipo_dato, c.no_nulo, c.pk, c.unico, c.auto,
                                                  c.default is not None)
        pks = sum(1 for c in s.columnas if c.pk) + sum(1 for r in s.restricciones if r.tipo == "PRIMARY KEY")
        if pks > 1:
            self.error(s, f"la tabla '{s.nombre}' declara más de una PRIMARY KEY")
        marco_tabla = Marco([RelVisible(s.nombre.lower(), s.nombre, simbolo.columnas)])
        for c in s.columnas:
            if c.auto and categoria(c.tipo_dato) != "ENTERO":
                self.error(c, f"AUTO_INCREMENT solo se permite en columnas enteras ('{c.nombre}' es {c.tipo_dato})")
            if c.default is not None:
                self.prohibido = "DEFAULT"
                t = self.expr(c.default)
                self.prohibido = None
                if not compatibles(c.tipo_dato, t):
                    self.error(c.default, f"el DEFAULT de '{c.nombre}' es {nombre_tipo(t)} pero la columna es {c.tipo_dato}")
            if c.check is not None:
                self.condicion(c.check, "CHECK", marco_tabla)
            if c.referencia:
                self.revisar_referencia(c, [c.nombre], c.referencia[0],
                                        [c.referencia[1]] if c.referencia[1] else [], simbolo)
        for r in s.restricciones:
            self.revisar_restriccion(r, simbolo, marco_tabla)
        self.tabla.declarar_relacion(simbolo)

    def revisar_restriccion(self, r, simbolo, marco_tabla):
        for col in r.columnas:
            if col.lower() not in simbolo.columnas:
                self.error(r, f"la restricción {r.tipo} usa la columna '{col}', que no existe en '{simbolo.nombre}'")
        if r.tipo == "CHECK":
            self.condicion(r.expresion, "CHECK", marco_tabla)
        elif r.tipo == "FOREIGN KEY":
            self.revisar_referencia(r, r.columnas, r.tabla_ref, r.columnas_ref, simbolo)

    def revisar_referencia(self, nodo, columnas, tabla_ref, columnas_ref, simbolo):
        ref = self.tabla.buscar_relacion(tabla_ref)
        if ref is None or ref.categoria != "TABLA":
            self.error(nodo, f"REFERENCES a la tabla '{tabla_ref}', que no existe")
            return
        if not columnas_ref:
            columnas_ref = [c.nombre for c in ref.columnas.values() if c.pk]
        if len(columnas_ref) != len(columnas):
            self.error(nodo, f"la llave foránea tiene {len(columnas)} columna(s) pero referencia {len(columnas_ref)}")
            return
        for propia, ajena in zip(columnas, columnas_ref):
            info_ref = ref.columnas.get(ajena.lower())
            if info_ref is None:
                self.error(nodo, f"la columna '{ajena}' no existe en la tabla referenciada '{tabla_ref}'")
                continue
            info = simbolo.columnas.get(propia.lower())
            if info and not compatibles(info.tipo, info_ref.tipo):
                self.error(nodo, f"la llave foránea '{propia}' es {info.tipo} pero '{tabla_ref}.{ajena}' es {info_ref.tipo}")
        simbolo.referencias.append(ref.nombre.lower())

    def s_CreateView(self, s):
        existe = self.tabla.buscar_relacion(s.nombre) is not None
        if existe:
            self.error(s, f"ya existe una tabla o vista llamada '{s.nombre}'")
        self.select(s.consulta)
        if existe:
            return
        simbolo = Simbolo(s.nombre, "VISTA", linea=s.linea)
        for nombre, tipo in s.consulta.columnas:
            simbolo.columnas.setdefault(nombre.lower(), InfoColumna(nombre, tipo))
        self.tabla.declarar_relacion(simbolo)

    def s_CreateIndex(self, s):
        tabla = self.relacion_existente(s, s.tabla, solo_tablas=True)
        if self.tabla.buscar_objeto("INDICE", s.nombre):
            self.error(s, f"el índice '{s.nombre}' ya existe")
        if tabla:
            for c in s.columnas:
                if c.lower() not in tabla.columnas:
                    self.error(s, f"el índice usa la columna '{c}', que no existe en '{s.tabla}'")
        self.tabla.declarar_objeto(Simbolo(s.nombre, "INDICE", linea=s.linea, tabla=s.tabla))

    def s_CreateObjeto(self, s):
        if self.tabla.buscar_objeto(s.tipo_objeto, s.nombre):
            self.error(s, f"{s.tipo_objeto} '{s.nombre}' ya existe")
        self.tabla.declarar_objeto(Simbolo(s.nombre, s.tipo_objeto, linea=s.linea))

    def s_CreateRutina(self, s):
        categoria_rutina = {"FUNCTION": "FUNCION", "PROCEDURE": "PROCEDIMIENTO", "TRIGGER": "TRIGGER"}[s.tipo_rutina]
        duplicada = False
        if self.tabla.buscar_rutina(s.nombre):
            self.error(s, f"ya existe una función, procedimiento o trigger llamado '{s.nombre}'")
            duplicada = True
        if self.tabla.buscar_relacion(s.nombre):
            self.error(s, f"'{s.nombre}' ya está declarado como tabla o vista")
            duplicada = True
        if s.tipo_rutina == "TRIGGER":
            self.relacion_existente(s, s.tabla, solo_tablas=True)
        simbolo = Simbolo(s.nombre, categoria_rutina, s.tipo_retorno, linea=s.linea,
                          parametros=[(p.nombre, p.tipo_dato) for p in s.parametros], tabla=s.tabla)
        # Se declara antes de analizar el cuerpo para permitir llamadas recursivas
        if not duplicada:
            self.tabla.declarar_rutina(simbolo)

        self.tabla.entrar(f"{s.tipo_rutina} {s.nombre}")
        anterior, self.rutina = self.rutina, simbolo
        for p in s.parametros:
            if self.tabla.declarar_variable(p.nombre, p.tipo_dato, "PARAMETRO", p.linea):
                self.error(p, f"el parámetro '{p.nombre}' está repetido")
        ultimo_select = None
        for interna in s.cuerpo:
            self.sentencia(interna)
            if isinstance(interna, A.SentenciaSelect):
                ultimo_select = interna
        self.rutina = anterior
        self.tabla.salir()

        if s.tipo_rutina == "FUNCTION":
            if ultimo_select is None:
                self.error(s, f"la función '{s.nombre}' no regresa ningún valor (falta un SELECT en su cuerpo)")
            else:
                columnas = ultimo_select.consulta.columnas
                if len(columnas) != 1:
                    self.error(ultimo_select, f"el SELECT que regresa la función '{s.nombre}' debe tener una "
                                              f"sola columna (tiene {len(columnas)})")
                elif not compatibles(s.tipo_retorno, columnas[0][1]):
                    self.error(ultimo_select, f"la función '{s.nombre}' debe regresar {s.tipo_retorno} "
                                              f"pero su SELECT regresa {nombre_tipo(columnas[0][1])}")

    def s_Alter(self, s):
        tabla = self.relacion_existente(s, s.tabla, solo_tablas=True)
        if tabla is None:
            return
        for a in s.acciones:
            if a.accion == "AGREGAR_COL":
                c = a.def_columna
                if c.nombre.lower() in tabla.columnas:
                    self.error(a, f"la columna '{c.nombre}' ya existe en '{s.tabla}'")
                else:
                    tabla.columnas[c.nombre.lower()] = InfoColumna(c.nombre, c.tipo_dato, c.no_nulo, c.pk,
                                                                   c.unico, c.auto, c.default is not None)
                if c.default is not None:
                    t = self.expr(c.default)
                    if not compatibles(c.tipo_dato, t):
                        self.error(c.default, f"el DEFAULT de '{c.nombre}' es {nombre_tipo(t)} pero la columna es {c.tipo_dato}")
            elif a.accion == "AGREGAR_RESTR":
                self.revisar_restriccion(a.restriccion, tabla,
                                         Marco([RelVisible(s.tabla.lower(), s.tabla, tabla.columnas)]))
            elif a.accion in ("ELIMINAR_COL", "TIPO_COL", "RENOMBRAR_COL"):
                info = tabla.columnas.get(a.nombre.lower())
                if info is None:
                    self.error(a, f"la columna '{a.nombre}' no existe en '{s.tabla}'")
                    continue
                if a.accion == "ELIMINAR_COL":
                    del tabla.columnas[a.nombre.lower()]
                elif a.accion == "TIPO_COL":
                    info.tipo = a.tipo_dato
                else:
                    if a.nuevo_nombre.lower() in tabla.columnas:
                        self.error(a, f"ya existe una columna llamada '{a.nuevo_nombre}' en '{s.tabla}'")
                        continue
                    del tabla.columnas[a.nombre.lower()]
                    info.nombre = a.nuevo_nombre
                    tabla.columnas[a.nuevo_nombre.lower()] = info

    def s_Drop(self, s):
        tipo = s.tipo_objeto
        if tipo in ("TABLE", "VIEW"):
            rel = self.tabla.buscar_relacion(s.nombre)
            esperado = "TABLA" if tipo == "TABLE" else "VISTA"
            if rel is None or rel.categoria != esperado:
                self.error(s, f"no se puede eliminar {tipo} '{s.nombre}': no existe")
                return
            if tipo == "TABLE" and s.modo != "CASCADE":
                dependientes = [r.nombre for r in self.tabla.relaciones.values()
                                if s.nombre.lower() in r.referencias and r is not rel]
                if dependientes:
                    self.error(s, f"no se puede eliminar '{s.nombre}': la referencian {', '.join(dependientes)} "
                                  f"(use CASCADE)")
                    return
            self.tabla.eliminar_relacion(s.nombre)
        elif tipo in ("FUNCTION", "PROCEDURE", "TRIGGER"):
            rutina = self.tabla.buscar_rutina(s.nombre)
            esperado = {"FUNCTION": "FUNCION", "PROCEDURE": "PROCEDIMIENTO", "TRIGGER": "TRIGGER"}[tipo]
            if rutina is None or rutina.categoria != esperado:
                self.error(s, f"no se puede eliminar {tipo} '{s.nombre}': no existe")
                return
            del self.tabla.rutinas[s.nombre.lower()]
        else:
            categoria_objeto = "INDICE" if tipo == "INDEX" else tipo
            if not self.tabla.buscar_objeto(categoria_objeto, s.nombre):
                self.error(s, f"no se puede eliminar {tipo} '{s.nombre}': no existe")
                return
            del self.tabla.objetos[(categoria_objeto, s.nombre.lower())]

    def s_Truncate(self, s):
        self.relacion_existente(s, s.tabla, solo_tablas=True)

    def s_RenameTable(self, s):
        tabla = self.relacion_existente(s, s.viejo, solo_tablas=True)
        if self.tabla.buscar_relacion(s.nuevo):
            self.error(s, f"ya existe una tabla o vista llamada '{s.nuevo}'")
            return
        if tabla:
            self.tabla.eliminar_relacion(s.viejo)
            tabla.nombre = s.nuevo
            self.tabla.relaciones[s.nuevo.lower()] = tabla

    # ---------------- DML ----------------

    def destino_modificable(self, nodo, nombre, operacion):
        """Tabla destino de INSERT/UPDATE/DELETE. Asignar a una función o vista es error."""
        rutina = self.tabla.buscar_rutina(nombre)
        if rutina is not None and not self.tabla.buscar_relacion(nombre):
            self.error(nodo, f"no se puede hacer {operacion} sobre '{nombre}': es "
                             f"{'una función' if rutina.categoria == 'FUNCION' else 'un ' + NOMBRE_CATEGORIA[rutina.categoria]}, no una tabla")
            return None
        rel = self.tabla.buscar_relacion(nombre)
        if rel is not None and rel.categoria == "VISTA":
            self.error(nodo, f"no se puede hacer {operacion} sobre la vista '{nombre}'")
            return None
        return self.relacion_existente(nodo, nombre, solo_tablas=True)

    def revisar_valor(self, expr, info, nombre_tabla):
        """El valor que se guarda en una columna: tipo, NOT NULL y longitud."""
        t = expr.tipo
        if isinstance(expr, A.Literal) and expr.valor is None and (info.no_nulo or info.pk):
            self.error(expr, f"la columna '{info.nombre}' de '{nombre_tabla}' no admite NULL")
        elif not compatibles(info.tipo, t):
            self.error(expr, f"no se puede guardar un valor {nombre_tipo(t)} en la columna "
                             f"'{info.nombre}' de tipo {info.tipo}")
        maximo = longitud_maxima(info.tipo)
        if maximo and isinstance(expr, A.Literal) and isinstance(expr.valor, str) and len(expr.valor) > maximo:
            self.error(expr, f"el texto '{expr.valor}' excede la longitud {maximo} de la columna '{info.nombre}'")

    def s_Insert(self, s):
        tabla = self.destino_modificable(s, s.tabla, "INSERT")
        for fila in s.filas:
            self.prohibido = "VALUES"
            for e in fila:
                self.expr(e)
            self.prohibido = None
        if tabla is None:
            return
        if s.columnas:
            vistas = set()
            infos = []
            for c in s.columnas:
                info = tabla.columnas.get(c.lower())
                if info is None:
                    self.error(s, f"la columna '{c}' no existe en la tabla '{s.tabla}'")
                elif c.lower() in vistas:
                    self.error(s, f"la columna '{c}' aparece dos veces en el INSERT")
                vistas.add(c.lower())
                infos.append(info)
            for info in tabla.columnas.values():
                if info.nombre.lower() not in vistas and (info.no_nulo or info.pk) \
                        and not info.auto and not info.tiene_default:
                    self.error(s, f"falta la columna obligatoria '{info.nombre}' (NOT NULL sin DEFAULT) "
                                  f"en el INSERT a '{s.tabla}'")
        else:
            infos = list(tabla.columnas.values())
        for fila in s.filas:
            if len(fila) != len(infos):
                self.error(fila[0] if fila else s, f"el INSERT a '{s.tabla}' da {len(fila)} valor(es) "
                                                    f"para {len(infos)} columna(s)")
                continue
            for e, info in zip(fila, infos):
                if info is not None:
                    self.revisar_valor(e, info, s.tabla)

    def s_Update(self, s):
        tabla = self.destino_modificable(s, s.tabla, "UPDATE")
        marco = Marco([RelVisible(s.tabla.lower(), s.tabla, tabla.columnas if tabla else {}, tabla is None)])
        self.marcos.append(marco)
        for a in s.asignaciones:
            self.prohibido = "SET"
            self.expr(a.expr)
            self.prohibido = None
            if tabla is None:
                continue
            info = tabla.columnas.get(a.destino.lower())
            if info is None:
                rutina = self.tabla.buscar_rutina(a.destino)
                if rutina is not None:
                    self.error(a, f"no se puede asignar un valor a '{a.destino}': es una función, no una columna")
                else:
                    self.error(a, f"la columna '{a.destino}' no existe en la tabla '{s.tabla}'")
                continue
            self.revisar_valor(a.expr, info, s.tabla)
        if s.where is not None:
            self.condicion(s.where, "WHERE")
        self.marcos.pop()

    def s_Delete(self, s):
        tabla = self.destino_modificable(s, s.tabla, "DELETE")
        self.marcos.append(Marco([RelVisible(s.tabla.lower(), s.tabla, tabla.columnas if tabla else {}, tabla is None)]))
        if s.where is not None:
            self.condicion(s.where, "WHERE")
        self.marcos.pop()

    def s_Declare(self, s):
        if s.valor is not None:
            self.prohibido = "DECLARE"
            t = self.expr(s.valor)
            self.prohibido = None
            if not compatibles(s.tipo_dato, t):
                self.error(s.valor, f"no se puede asignar un valor {nombre_tipo(t)} a la variable "
                                    f"'{s.nombre}' de tipo {s.tipo_dato}")
        if self.tabla.buscar_rutina(s.nombre) and self.tabla.buscar_rutina(s.nombre).categoria == "FUNCION":
            self.error(s, f"'{s.nombre}' es una función; no se puede declarar una variable con ese nombre")
        previo = self.tabla.declarar_variable(s.nombre, s.tipo_dato, "VARIABLE", s.linea)
        if previo is not None:
            self.error(s, f"la variable '{s.nombre}' ya fue declarada en este alcance (línea {previo.linea})")

    # ---------------- DCL / TCL ----------------

    def s_Dcl(self, s):
        self.relacion_existente(s, s.tabla)

    def s_Tcl(self, s):
        if s.op == "BEGIN":
            self.transacciones = [(None, self.tabla.respaldo())]
        elif s.op == "SAVEPOINT":
            if not self.transacciones:
                self.error(s, "SAVEPOINT fuera de una transacción (falta BEGIN)")
                return
            self.transacciones.append((s.nombre.lower(), self.tabla.respaldo()))
        elif s.op == "ROLLBACK":
            if s.nombre:
                for i in range(len(self.transacciones) - 1, 0, -1):
                    if self.transacciones[i][0] == s.nombre.lower():
                        self.tabla.restaurar(self.transacciones[i][1])
                        del self.transacciones[i + 1:]
                        return
                self.error(s, f"el punto de guardado '{s.nombre}' no existe")
            elif self.transacciones:
                self.tabla.restaurar(self.transacciones[0][1])
                self.transacciones = []
        elif s.op == "COMMIT":
            self.transacciones = []

    # ==================================================================
    #  Consultas
    # ==================================================================

    def relacion_existente(self, nodo, nombre, solo_tablas=False):
        rel = self.tabla.buscar_relacion(nombre)
        if rel is None or (solo_tablas and rel.categoria != "TABLA"):
            if rel is not None:
                self.error(nodo, f"'{nombre}' es una vista; esta operación requiere una tabla")
            elif self.tabla.buscar_rutina(nombre):
                self.error(nodo, f"'{nombre}' es una función o procedimiento, no una tabla")
            else:
                self.error(nodo, f"la tabla '{nombre}' no existe")
            return None
        return rel

    def buscar_cte(self, nombre):
        for nivel in reversed(self.ctes):
            if nombre.lower() in nivel:
                return nivel[nombre.lower()]
        return None

    def select(self, sel):
        """Analiza un SELECT completo y deja en sel.columnas [(nombre, tipo)]."""
        self.ctes.append({})
        for cte in sel.ctes:
            if cte.nombre.lower() in self.ctes[-1]:
                self.error(cte, f"la CTE '{cte.nombre}' está repetida")
            self.select(cte.consulta)
            columnas = cte.consulta.columnas
            if cte.columnas:
                if len(cte.columnas) != len(columnas):
                    self.error(cte, f"la CTE '{cte.nombre}' declara {len(cte.columnas)} columna(s) pero su "
                                    f"consulta regresa {len(columnas)}")
                columnas = [(n, t) for n, (_, t) in zip(cte.columnas, columnas)]
            simbolo = Simbolo(cte.nombre, "CTE", alcance="consulta", linea=cte.linea)
            for n, t in columnas:
                simbolo.columnas.setdefault(n.lower(), InfoColumna(n, t))
            self.ctes[-1][cte.nombre.lower()] = simbolo
            self.tabla.historial.append(simbolo)

        resultados = [self.consulta(c) for c in sel.consultas]
        columnas, marco = resultados[0]
        for (otras, _), op, c in zip(resultados[1:], sel.operadores, sel.consultas[1:]):
            if len(otras) != len(columnas):
                self.error(c, f"{op.replace('_', ' ')}: las consultas tienen distinto número de columnas "
                              f"({len(columnas)} y {len(otras)})")
                continue
            nuevas = []
            for (n, t1), (_, t2) in zip(columnas, otras):
                if not compatibles(t1, t2):
                    self.error(c, f"{op.replace('_', ' ')}: la columna '{n}' es {nombre_tipo(t1)} en una consulta "
                                  f"y {nombre_tipo(t2)} en la otra")
                nuevas.append((n, unir_tipos(t1, t2)))
            columnas = nuevas

        if sel.orden:
            if sel.operadores:      # con UNION solo se puede ordenar por las columnas del resultado
                marco = Marco(salida={n.lower(): t for n, t in columnas})
            self.marcos.append(marco)
            agrupada = len(sel.consultas) == 1 and sel.consultas[0].agrupada
            for item in sel.orden:
                self.prohibido = None if agrupada else "ORDER BY (la consulta no está agrupada)"
                self.expr(item.expr)
                if agrupada:
                    self.verificar_agrupacion(item.expr, self._claves, permitir_salida=True)
            self.prohibido = None
            self.marcos.pop()
        sel.columnas = columnas
        self.ctes.pop()
        return columnas

    def fuente(self, nodo, marco):
        """Agrega al marco las relaciones de un elemento del FROM."""
        if isinstance(nodo, A.Join):
            self.fuente(nodo.izq, marco)
            self.fuente(nodo.der, marco)
            if nodo.condicion is not None:
                self.marcos.append(marco)
                self.condicion(nodo.condicion, "ON")
                self.marcos.pop()
            return
        alias = (nodo.alias or (nodo.nombre if isinstance(nodo, A.TablaRef) else "subconsulta")).lower()
        if any(r.alias == alias for r in marco.relaciones):
            self.error(nodo, f"el nombre o alias '{alias}' se usa dos veces en el FROM")
        if isinstance(nodo, A.TablaDerivada):
            self.select(nodo.consulta)
            columnas = {}
            for n, t in nodo.consulta.columnas:
                columnas.setdefault(n.lower(), InfoColumna(n, t))
            marco.relaciones.append(RelVisible(alias, "subconsulta", columnas))
            return
        simbolo = self.buscar_cte(nodo.nombre) or self.tabla.buscar_relacion(nodo.nombre)
        if simbolo is None:
            if self.tabla.buscar_rutina(nodo.nombre):
                self.error(nodo, f"'{nodo.nombre}' es una función o procedimiento, no una tabla")
            else:
                self.error(nodo, f"la tabla '{nodo.nombre}' no existe")
            marco.relaciones.append(RelVisible(alias, nodo.nombre, {}, desconocida=True))
            return
        marco.relaciones.append(RelVisible(alias, simbolo.nombre, simbolo.columnas))

    def consulta(self, c):
        marco = Marco()
        for f in c.desde:
            self.fuente(f, marco)
        self.marcos.append(marco)

        if c.where is not None:
            self.condicion(c.where, "WHERE")

        for g in c.group_by:
            self.prohibido = "GROUP BY"
            self.expr(g)
        self.prohibido = None
        claves = {_clave(g) for g in c.group_by}

        c.agrupada = bool(c.group_by) or any(_contiene_agregado(i.expr) for i in c.items if i.expr) \
            or (c.having is not None and _contiene_agregado(c.having))

        columnas = []
        for item in c.items:
            if item.expr is None:      # SELECT *
                if c.agrupada:
                    self.error(item, "no se puede usar SELECT * en una consulta con GROUP BY o agregados")
                if not marco.relaciones:
                    self.error(item, "SELECT * requiere una cláusula FROM")
                vistos = {n for n, _ in columnas}
                for rel in marco.relaciones:
                    for info in rel.columnas.values():
                        if info.nombre.lower() not in vistos:
                            columnas.append((info.nombre, info.tipo))
                            vistos.add(info.nombre.lower())
                continue
            t = self.expr(item.expr)
            columnas.append((item.nombre_salida, t))

        if c.having is not None:
            self.condicion(c.having, "HAVING", permitir_agregados=True)

        self._claves = claves
        if c.agrupada:
            for item in c.items:
                if item.expr is not None:
                    self.verificar_agrupacion(item.expr, claves)
            if c.having is not None:
                self.verificar_agrupacion(c.having, claves)

        marco.salida = {n.lower(): t for n, t in columnas}
        self.marcos.pop()
        return columnas, marco

    def verificar_agrupacion(self, e, claves, permitir_salida=False):
        """En una consulta agrupada, toda columna fuera de un agregado debe estar en GROUP BY."""
        if _clave(e) in claves:
            return
        if isinstance(e, A.LlamadaFuncion) and e.nombre in AGREGADOS and e.ventana is None:
            return
        if isinstance(e, (A.Exists, A.SubconsultaEscalar)):
            return
        if isinstance(e, A.InSubconsulta):
            self.verificar_agrupacion(e.expr, claves, permitir_salida)
            return
        if isinstance(e, A.Columna):
            origen = getattr(e, "origen", None)
            if origen and origen[0] == "salida" and permitir_salida:
                return
            if origen and origen[0] == len(self.marcos) and origen[0] != "salida":
                nombre = f"{e.tabla}.{e.nombre}" if e.tabla else e.nombre
                self.error(e, f"la columna '{nombre}' debe aparecer en GROUP BY o dentro de una función de agregado")
            return
        if dataclasses.is_dataclass(e):
            for f in dataclasses.fields(e):
                self.verificar_agrupacion(getattr(e, f.name), claves, permitir_salida)
        elif isinstance(e, (list, tuple)):
            for x in e:
                self.verificar_agrupacion(x, claves, permitir_salida)

    def condicion(self, e, clausula, marco=None, permitir_agregados=False):
        if marco is not None:
            self.marcos.append(marco)
        anterior = self.prohibido
        self.prohibido = None if permitir_agregados else clausula
        t = self.expr(e)
        self.prohibido = anterior
        if not es_booleano(t):
            self.error(e, f"la condición de {clausula} debe ser booleana, pero es {nombre_tipo(t)}")
        if marco is not None:
            self.marcos.pop()

    # ==================================================================
    #  Expresiones
    # ==================================================================

    def expr(self, e):
        metodo = getattr(self, "e_" + type(e).__name__)
        e.tipo = metodo(e)
        return e.tipo

    def e_Literal(self, e):
        return tipo_literal(e.valor)

    def e_Columna(self, e):
        nombre = e.nombre.lower()
        if e.tabla:
            alias = e.tabla.lower()
            for nivel in range(len(self.marcos) - 1, -1, -1):
                for rel in self.marcos[nivel].relaciones:
                    if rel.alias == alias or (rel.nombre.lower() == alias and rel.alias == rel.nombre.lower()):
                        if rel.desconocida:
                            return DESCONOCIDO
                        info = rel.columnas.get(nombre)
                        if info is None:
                            return self.error(e, f"la columna '{e.nombre}' no existe en '{e.tabla}'")
                        e.simbolo, e.origen = "columna", (nivel + 1, rel.alias, nombre)
                        return info.tipo
            return self.error(e, f"la tabla o alias '{e.tabla}' no está en el FROM de esta consulta")

        for nivel in range(len(self.marcos) - 1, -1, -1):
            marco = self.marcos[nivel]
            # En ORDER BY los alias de salida tienen prioridad (como en el programa generado)
            if nombre in marco.salida and nivel == len(self.marcos) - 1:
                e.simbolo, e.origen = "columna", ("salida", "", nombre)
                return marco.salida[nombre]
            encontradas = [rel for rel in marco.relaciones if nombre in rel.columnas]
            if len(encontradas) > 1:
                nombres = " y ".join(r.alias for r in encontradas)
                return self.error(e, f"la columna '{e.nombre}' es ambigua (existe en {nombres}); "
                                     f"califíquela con la tabla")
            if encontradas:
                rel = encontradas[0]
                e.simbolo, e.origen = "columna", (nivel + 1, rel.alias, nombre)
                return rel.columnas[nombre].tipo
            if any(rel.desconocida for rel in marco.relaciones):
                return DESCONOCIDO
        variable = self.tabla.buscar_variable(e.nombre)
        if variable is not None:
            e.simbolo = variable.categoria.lower()
            return variable.tipo
        if self.tabla.buscar_rutina(e.nombre):
            return self.error(e, f"'{e.nombre}' es una función; para usarla escriba {e.nombre}(...)")
        donde = f" dentro de {NOMBRE_CATEGORIA[self.rutina.categoria]} '{self.rutina.nombre}'" if self.rutina else ""
        return self.error(e, f"la columna o variable '{e.nombre}' no está declarada{donde}")

    def e_Binaria(self, e):
        a, b = self.expr(e.izq), self.expr(e.der)
        if e.op in ("AND", "OR"):
            for lado, t in ((e.izq, a), (e.der, b)):
                if not es_booleano(t):
                    self.error(lado, f"el operador {e.op} requiere condiciones booleanas, pero recibió {nombre_tipo(t)}")
            return "BOOLEAN"
        if e.op in ("=", "<>", ">", "<", ">=", "<="):
            if not compatibles(a, b):
                self.error(e, f"no se puede comparar {nombre_tipo(a)} con {nombre_tipo(b)} usando '{e.op}'")
            return "BOOLEAN"
        if e.op == "||":
            return "VARCHAR"
        # + - * / %
        if not (es_numerico(a) and es_numerico(b)):
            return self.error(e, f"no se puede aplicar '{e.op}' entre {nombre_tipo(a)} y {nombre_tipo(b)}")
        if categoria(a) == "NULL":
            return b
        if categoria(b) == "NULL":
            return a
        if DESCONOCIDO in (a, b):
            return DESCONOCIDO
        return "INT" if categoria(a) == categoria(b) == "ENTERO" else "DECIMAL"

    def e_Unaria(self, e):
        t = self.expr(e.expr)
        if e.op == "NOT":
            if not es_booleano(t):
                self.error(e, f"NOT requiere una condición booleana, pero recibió {nombre_tipo(t)}")
            return "BOOLEAN"
        if not es_numerico(t):
            return self.error(e, f"no se puede aplicar el signo '-' a un valor {nombre_tipo(t)}")
        return t

    def e_Between(self, e):
        t, a, b = self.expr(e.expr), self.expr(e.bajo), self.expr(e.alto)
        for limite, tl in ((e.bajo, a), (e.alto, b)):
            if not compatibles(t, tl):
                self.error(limite, f"BETWEEN compara {nombre_tipo(t)} con un límite {nombre_tipo(tl)}")
        return "BOOLEAN"

    def e_InLista(self, e):
        t = self.expr(e.expr)
        for v in e.valores:
            tv = self.expr(v)
            if not compatibles(t, tv):
                self.error(v, f"IN compara {nombre_tipo(t)} con un valor {nombre_tipo(tv)}")
        return "BOOLEAN"

    def subconsulta(self, sel, nodo, una_columna=True):
        anterior, self.prohibido = self.prohibido, None
        columnas = self.select(sel)
        self.prohibido = anterior
        if una_columna and len(columnas) != 1:
            self.error(nodo, f"la subconsulta debe regresar una sola columna (regresa {len(columnas)})")
            return DESCONOCIDO
        return columnas[0][1] if columnas else DESCONOCIDO

    def e_InSubconsulta(self, e):
        t = self.expr(e.expr)
        ts = self.subconsulta(e.consulta, e)
        if not compatibles(t, ts):
            self.error(e, f"IN compara {nombre_tipo(t)} con una subconsulta de tipo {nombre_tipo(ts)}")
        return "BOOLEAN"

    def e_Like(self, e):
        t, p = self.expr(e.expr), self.expr(e.patron)
        operador = "ILIKE" if e.insensible else "LIKE"
        for lado, tl in ((e.expr, t), (e.patron, p)):
            if not es_texto(tl):
                self.error(lado, f"{operador} solo se aplica a texto, pero recibió {nombre_tipo(tl)}")
        return "BOOLEAN"

    def e_EsNulo(self, e):
        self.expr(e.expr)
        return "BOOLEAN"

    def e_Exists(self, e):
        self.subconsulta(e.consulta, e, una_columna=False)
        return "BOOLEAN"

    def e_SubconsultaEscalar(self, e):
        return self.subconsulta(e.consulta, e)

    def e_Case(self, e):
        tb = self.expr(e.base) if e.base is not None else None
        resultado = None
        ramas = [r for _, r in e.casos] + ([e.otro] if e.otro is not None else [])
        for cond, _ in e.casos:
            tc = self.expr(cond)
            if e.base is not None:
                if not compatibles(tb, tc):
                    self.error(cond, f"CASE compara {nombre_tipo(tb)} con un WHEN de tipo {nombre_tipo(tc)}")
            elif not es_booleano(tc):
                self.error(cond, f"la condición de WHEN debe ser booleana, pero es {nombre_tipo(tc)}")
        for r in ramas:
            tr = self.expr(r)
            if resultado is not None and not compatibles(resultado, tr):
                self.error(r, f"las ramas del CASE tienen tipos incompatibles ({nombre_tipo(resultado)} y "
                              f"{nombre_tipo(tr)})")
                continue
            resultado = tr if resultado is None else unir_tipos(resultado, tr)
        return resultado

    def e_LlamadaFuncion(self, e):
        nombre = e.nombre

        # ----- funciones de ventana: f(...) OVER (PARTITION BY ... ORDER BY ...)
        if e.ventana is not None:
            if nombre not in AGREGADOS and nombre not in DE_VENTANA:
                return self.error(e, f"{nombre} no es una función de ventana (OVER solo se usa con "
                                     f"ROW_NUMBER, RANK, DENSE_RANK o un agregado)")
            if self.prohibido:
                self.error(e, f"no se permiten funciones de ventana en {self.prohibido}")
            anterior, self.prohibido = self.prohibido, "OVER"
            for p in e.ventana.particion:
                self.expr(p)
            for o in e.ventana.orden:
                self.expr(o.expr)
            self.prohibido = anterior
            if nombre in DE_VENTANA:
                if e.args or e.estrella:
                    self.error(e, f"{nombre}() no recibe argumentos")
                return "INT"
            return self._agregado(e)

        if nombre in DE_VENTANA:
            return self.error(e, f"{nombre}() requiere una cláusula OVER (...)")

        # ----- agregados
        if nombre in AGREGADOS:
            if self.prohibido:
                return self.error(e, f"no se permiten funciones de agregado ({nombre}) en {self.prohibido}")
            return self._agregado(e)

        # ----- funciones escalares predefinidas
        if nombre in FUNCIONES:
            minimo, maximo, esperadas, retorno = FUNCIONES[nombre]
            tipos = [self.expr(a) for a in e.args]
            if len(tipos) < minimo or (maximo is not None and len(tipos) > maximo):
                rango = str(minimo) if minimo == maximo else (f"{minimo} o más" if maximo is None
                                                              else f"de {minimo} a {maximo}")
                return self.error(e, f"la función {nombre} espera {rango} argumento(s) pero recibió {len(tipos)}")
            if esperadas:
                for i, (a, t, cat) in enumerate(zip(e.args, tipos, esperadas), 1):
                    ok = es_texto(t) if cat == "TEXTO" else es_numerico(t) if cat == "NUM" else \
                        categoria(t) in ("ENTERO", "NULL", DESCONOCIDO)
                    if not ok:
                        legible = {"TEXTO": "texto", "NUM": "un número", "ENTERO": "un entero"}[cat]
                        self.error(a, f"el argumento {i} de {nombre} debe ser {legible}, pero es {nombre_tipo(t)}")
            if nombre in ("COALESCE", "NULLIF"):
                resultado = None
                for a, t in zip(e.args, tipos):
                    if resultado is not None and not compatibles(resultado, t):
                        self.error(a, f"{nombre} mezcla tipos incompatibles ({nombre_tipo(resultado)} y {nombre_tipo(t)})")
                    resultado = t if resultado is None else unir_tipos(resultado, t)
                return resultado
            return tipos[0] if retorno == "=1" else retorno

        # ----- funciones definidas por el usuario (CREATE FUNCTION)
        rutina = self.tabla.buscar_rutina(nombre)
        tipos = [self.expr(a) for a in e.args]
        if rutina is None:
            if self.tabla.buscar_relacion(nombre):
                return self.error(e, f"'{nombre.lower()}' es una tabla, no una función")
            return self.error(e, f"la función '{nombre.lower()}' no está declarada")
        if rutina.categoria != "FUNCION":
            return self.error(e, f"'{rutina.nombre}' es un {NOMBRE_CATEGORIA[rutina.categoria]}: no regresa un valor y "
                                 f"no se puede usar en una expresión")
        if len(tipos) != len(rutina.parametros):
            return self.error(e, f"la función '{rutina.nombre}' espera {len(rutina.parametros)} argumento(s) "
                                 f"pero recibió {len(tipos)}")
        for i, (a, t, (pnombre, ptipo)) in enumerate(zip(e.args, tipos, rutina.parametros), 1):
            if not compatibles(ptipo, t):
                self.error(a, f"el argumento {i} de '{rutina.nombre}' ({pnombre}) debe ser {ptipo}, "
                              f"pero es {nombre_tipo(t)}")
        return rutina.tipo

    def _agregado(self, e):
        nombre = e.nombre
        if e.estrella:
            if nombre != "COUNT":
                return self.error(e, f"solo COUNT acepta '*' ({nombre}(*) no es válido)")
            return "INT"
        if len(e.args) != 1:
            return self.error(e, f"la función {nombre} espera 1 argumento pero recibió {len(e.args)}")
        anterior, self.prohibido = self.prohibido, f"el argumento de {nombre}"
        t = self.expr(e.args[0])
        self.prohibido = anterior
        if nombre == "COUNT":
            return "INT"
        if nombre in ("SUM", "AVG") and not es_numerico(t):
            return self.error(e.args[0], f"{nombre} requiere valores numéricos, pero recibió {nombre_tipo(t)}")
        if nombre == "AVG":
            return "DECIMAL"
        if nombre == "SUM":
            return "INT" if categoria(t) == "ENTERO" else ("DECIMAL" if categoria(t) == "DECIMAL" else t)
        return t
