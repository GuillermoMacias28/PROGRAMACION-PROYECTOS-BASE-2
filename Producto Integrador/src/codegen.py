"""
codegen.py — FASE 4: Generación de código intermedio
=====================================================

Recorre el AST ANOTADO por el análisis semántico y lo traduce a una lista
lineal de CUARTETOS  (operador, operando1, operando2, resultado).

  * Expresiones -> código de TRES DIRECCIONES con temporales T1, T2, ...
    agrupado en bloques E1, E2, ... (DEF_EXPR ... FIN_EXPR) que se evalúan
    fila por fila. El CASE usa saltos y etiquetas (SALTAR_SI_FALSO, SALTAR,
    ETIQUETA) y las funciones usan PARAM / CALL f, n / RETURN, como en las
    notas de clase.

        salario * 1.1   ->   COL     -     salario  T1
                             CONST   1.1   -        T2
                             *       T1    T2       T3

  * Consultas -> operaciones de álgebra relacional sobre relaciones R1, R2...
        SCAN (lectura), FILTRAR (σ), AGRUPAR (γ), PROYECTAR (π), JOIN_*,
        ORDENAR, LIMITAR, UNION ...
    Las subconsultas dentro de expresiones son rutinas S1, S2, ... que
    reciben la fila exterior (así funcionan las correlacionadas).

  * El resto de sentencias (DDL, DML, DCL, TCL) son un cuarteto cada una.

codegen_python.py traduce estos cuartetos a Python.
"""

import ast_nodes as A


# ======================================================================
#  Cuarteto
# ======================================================================

class Cuadruplo:
    __slots__ = ("op", "arg1", "arg2", "res")

    def __init__(self, op, arg1=None, arg2=None, res=None):
        self.op, self.arg1, self.arg2, self.res = op, arg1, arg2, res

    def __iter__(self):
        return iter((self.op, self.arg1, self.arg2, self.res))

    def __repr__(self):
        return f"({self.op}, {self.arg1!r}, {self.arg2!r}, {self.res!r})"


def formatear(valor):
    """Representación legible de un argumento del cuádruplo."""
    if valor is None:
        return "-"
    if isinstance(valor, str):
        return valor
    if isinstance(valor, bool):
        return "TRUE" if valor else "FALSE"
    if isinstance(valor, (int, float)):
        return str(valor)
    if isinstance(valor, Literal):
        v = valor.valor
        if v is None:
            return "NULL"
        if isinstance(v, bool):
            return "TRUE" if v else "FALSE"
        return repr(v)
    if isinstance(valor, (ItemProyeccion, ClaveOrden)):
        return str(valor)
    if isinstance(valor, dict):
        return "{" + ", ".join(f"{k}: {formatear(v)}" for k, v in valor.items()
                               if v not in (None, False, [], ())) + "}"
    if isinstance(valor, (list, tuple)):
        return "[" + ", ".join(formatear(v) for v in valor) + "]"
    return str(valor)


class Literal:
    """Valor constante dentro de un cuádruplo CONST (para distinguir 'texto' de nombres)."""
    __slots__ = ("valor",)

    def __init__(self, valor):
        self.valor = valor

    def __repr__(self):
        return repr(self.valor)


class ItemProyeccion(tuple):
    """(nombre_columna_salida, bloque_expresion) — se imprime como 'E5 AS nombre'."""
    def __str__(self):
        nombre, bloque = self
        return nombre if bloque is None else f"{bloque} AS {nombre}"


class ClaveOrden(tuple):
    """(bloque, descendente, nulos_primero)"""
    def __str__(self):
        bloque, desc, nulos = self
        s = f"{bloque} {'DESC' if desc else 'ASC'}"
        if nulos is not None:
            s += " NULLS FIRST" if nulos else " NULLS LAST"
        return s



AGREGADOS = {"COUNT", "SUM", "AVG", "MAX", "MIN"}
OP_INTERMEDIO = {"=": "==", "<>": "!="}     # en el código intermedio "=" es asignación


# ======================================================================
#  Generador
# ======================================================================

class GeneradorIntermedio:

    def __init__(self):
        self.codigo = []          # secuencia principal de cuartetos
        self.pila_expr = []       # bloques de expresión abiertos
        self.cont = {"T": 0, "L": 0, "R": 0, "E": 0, "S": 0, "V": 0, "P": 0}
        self.en_funcion = []      # última relación SELECT de cada FUNCTION abierta

    def nuevo(self, prefijo):
        self.cont[prefijo] += 1
        return f"{prefijo}{self.cont[prefijo]}"

    def emitir(self, op, arg1=None, arg2=None, res=None):
        destino = self.pila_expr[-1] if self.pila_expr else self.codigo
        destino.append(Cuadruplo(op, arg1, arg2, res))
        return res

    # ------------------------------------------------------------------

    def generar(self, programa):
        for i, s in enumerate(programa.sentencias, 1):
            self.emitir("SENTENCIA", i, s.texto, s.linea)
            self.sentencia(s)
            self.emitir("FIN_SENTENCIA", i, None, None)
        return self.codigo

    def sentencia(self, s):
        getattr(self, "s_" + type(s).__name__)(s)

    # ==================================================================
    #  Expresiones -> código de tres direcciones
    # ==================================================================

    def bloque_expr(self, e):
        """Bloque DEF_EXPR ... FIN_EXPR con el código de la expresión. Regresa su nombre (E#)."""
        nombre = self.nuevo("E")
        self.pila_expr.append([])
        t = self.expr(e)
        self.emitir("RETURN", t, None, None)
        cuerpo = self.pila_expr.pop()
        # Los bloques terminados van a la secuencia principal: un bloque anidado
        # (argumento de un agregado) queda definido antes del bloque que lo usa.
        self.codigo.append(Cuadruplo("DEF_EXPR", None, None, nombre))
        self.codigo.extend(cuerpo)
        self.codigo.append(Cuadruplo("FIN_EXPR", None, None, nombre))
        return nombre

    def subconsulta(self, sel):
        """Subconsulta dentro de una expresión: rutina S# que recibe la fila exterior."""
        guardada, self.pila_expr = self.pila_expr, []
        etiqueta = self.nuevo("S")
        self.emitir("DEF_SUB", None, None, etiqueta)
        relacion = self.select(sel)
        self.emitir("FIN_SUB", relacion, None, etiqueta)
        self.pila_expr = guardada
        return etiqueta

    def temporal(self, op, a1=None, a2=None):
        return self.emitir(op, a1, a2, self.nuevo("T"))

    def negar_si(self, negado, t):
        return self.temporal("NOT", t) if negado else t

    def expr(self, e):
        if isinstance(e, A.Literal):
            return self.temporal("CONST", Literal(e.valor))
        if isinstance(e, A.Columna):
            return self.temporal("COL", e.tabla, e.nombre)
        if isinstance(e, A.Binaria):
            a = self.expr(e.izq)
            b = self.expr(e.der)
            return self.temporal(OP_INTERMEDIO.get(e.op, e.op), a, b)
        if isinstance(e, A.Unaria):
            t = self.expr(e.expr)
            return self.temporal("NEG" if e.op == "-" else "NOT", t)
        if isinstance(e, A.Between):
            # a BETWEEN b AND c   ==>   a >= b AND a <= c
            a, b, c = self.expr(e.expr), self.expr(e.bajo), self.expr(e.alto)
            t = self.temporal("AND", self.temporal(">=", a, b), self.temporal("<=", a, c))
            return self.negar_si(e.negado, t)
        if isinstance(e, A.InLista):
            a = self.expr(e.expr)
            valores = [self.expr(v) for v in e.valores]
            return self.negar_si(e.negado, self.temporal("IN_LISTA", a, valores))
        if isinstance(e, A.InSubconsulta):
            a = self.expr(e.expr)
            s = self.subconsulta(e.consulta)
            return self.negar_si(e.negado, self.temporal("IN_SUB", a, s))
        if isinstance(e, A.Like):
            a, p = self.expr(e.expr), self.expr(e.patron)
            return self.negar_si(e.negado, self.temporal("ILIKE" if e.insensible else "LIKE", a, p))
        if isinstance(e, A.EsNulo):
            return self.temporal("IS_NOT_NULL" if e.negado else "IS_NULL", self.expr(e.expr))
        if isinstance(e, A.Exists):
            return self.temporal("EXISTS", self.subconsulta(e.consulta))
        if isinstance(e, A.SubconsultaEscalar):
            return self.temporal("ESCALAR", self.subconsulta(e.consulta))
        if isinstance(e, A.Case):
            return self.case(e)
        if isinstance(e, A.LlamadaFuncion):
            return self.funcion(e)
        raise NotImplementedError(type(e).__name__)

    def case(self, e):
        """
        CASE WHEN c1 THEN v1 ELSE v2 END     (saltos y etiquetas, como en las notas)

            (evaluar c1) -> T1
            SALTAR_SI_FALSO  T1  -  L2
            (evaluar v1) ;  =  v1 - Tr
            SALTAR           -   -  L1
            ETIQUETA         -   -  L2
            (evaluar v2) ;  =  v2 - Tr
            ETIQUETA         -   -  L1
        """
        base = self.expr(e.base) if e.base is not None else None
        resultado = self.nuevo("T")
        fin = self.nuevo("L")
        for cond, valor in e.casos:
            t = self.expr(cond)
            if base is not None:
                t = self.temporal("==", base, t)
            siguiente = self.nuevo("L")
            self.emitir("SALTAR_SI_FALSO", t, None, siguiente)
            self.emitir("=", self.expr(valor), None, resultado)
            self.emitir("SALTAR", None, None, fin)
            self.emitir("ETIQUETA", None, None, siguiente)
        otro = self.expr(e.otro) if e.otro is not None else self.temporal("CONST", Literal(None))
        self.emitir("=", otro, None, resultado)
        self.emitir("ETIQUETA", None, None, fin)
        return resultado

    def funcion(self, e):
        if e.ventana is not None:
            arg = "*" if e.estrella or not e.args else self.bloque_expr(e.args[0])
            info = {"particion": [self.bloque_expr(p) for p in e.ventana.particion],
                    "orden": [self.clave_orden(o) for o in e.ventana.orden]}
            return self.temporal("VENTANA_" + e.nombre, arg, info)
        if e.nombre in AGREGADOS:
            if e.estrella:
                return self.temporal("AGR_" + e.nombre, "*")
            arg = self.bloque_expr(e.args[0])
            return self.temporal("AGR_" + e.nombre, arg, "DISTINCT" if e.distinto else None)
        # PARAM a1 ; PARAM a2 ; CALL f, 2, T
        temporales = [self.expr(a) for a in e.args]
        for t in temporales:
            self.emitir("PARAM", t, None, None)
        return self.temporal("CALL", e.nombre, len(temporales))

    def clave_orden(self, item):
        return ClaveOrden((self.bloque_expr(item.expr), item.desc, item.nulos_primero))

    # ==================================================================
    #  Consultas -> álgebra relacional
    # ==================================================================

    def relacion(self, op, a1=None, a2=None):
        return self.emitir(op, a1, a2, self.nuevo("R"))

    def select(self, sel):
        for cte in sel.ctes:
            r = self.select(cte.consulta)
            if cte.columnas:
                r = self.relacion("RENOMBRAR_COLS", r, cte.columnas)
            self.emitir("DEF_CTE", r, None, cte.nombre)
        # TOP n se aplica después de ORDER BY (si la consulta no tiene UNION, etc.)
        top_al_final = not sel.operadores and sel.consultas[0].top is not None
        r = self.consulta(sel.consultas[0], aplicar_top=not top_al_final)
        for op, c in zip(sel.operadores, sel.consultas[1:]):
            r = self.relacion(op, r, self.consulta(c))
        if sel.orden:
            r = self.relacion("ORDENAR", r, [self.clave_orden(o) for o in sel.orden])
        if top_al_final:
            r = self.relacion("LIMITAR", r, (sel.consultas[0].top, 0))
        if sel.limite is not None or sel.desplazamiento:
            r = self.relacion("LIMITAR", r, (sel.limite, sel.desplazamiento))
        return r

    def consulta(self, c, aplicar_top=True):
        # FROM -> WHERE -> GROUP BY -> HAVING -> SELECT -> DISTINCT -> TOP
        r = None
        for f in c.desde:
            r2 = self.fuente(f)
            r = r2 if r is None else self.relacion("JOIN_CROSS", (r, r2), None)
        if r is None:
            r = self.relacion("FILA_VACIA")
        if c.where is not None:
            r = self.relacion("FILTRAR", r, self.bloque_expr(c.where))
        if c.agrupada:            # anotado por el semántico (GROUP BY o agregados)
            r = self.relacion("AGRUPAR", r, [self.bloque_expr(g) for g in c.group_by])
        if c.having is not None:
            r = self.relacion("FILTRAR", r, self.bloque_expr(c.having))
        items = [ItemProyeccion(("*", None)) if i.expr is None
                 else ItemProyeccion((i.nombre_salida, self.bloque_expr(i.expr))) for i in c.items]
        r = self.relacion("PROYECTAR", r, items)
        if c.distinto:
            r = self.relacion("DISTINTO", r)
        if c.top is not None and aplicar_top:
            r = self.relacion("LIMITAR", r, (c.top, 0))
        return r

    def fuente(self, f):
        if isinstance(f, A.Join):
            izq = self.fuente(f.izq)
            der = self.fuente(f.der)
            cond = self.bloque_expr(f.condicion) if f.condicion is not None else None
            return self.relacion("JOIN_" + f.tipo, (izq, der), cond)
        if isinstance(f, A.TablaRef):
            return self.relacion("SCAN", f.nombre, f.alias or f.nombre)
        r = self.select(f.consulta)
        return self.relacion("ALIAS", r, f.alias) if f.alias else r

    # ==================================================================
    #  Sentencias
    # ==================================================================

    def s_SentenciaSelect(self, s):
        r = self.select(s.consulta)
        if self.en_funcion:
            self.en_funcion[-1] = r          # una FUNCTION regresa su último SELECT
        else:
            self.emitir("MOSTRAR", r, None, None)

    def s_Insert(self, s):
        for fila in s.filas:
            self.emitir("INSERTAR", s.tabla, s.columnas, [self.bloque_expr(e) for e in fila])

    def s_Update(self, s):
        asignaciones = [ItemProyeccion((a.destino, self.bloque_expr(a.expr))) for a in s.asignaciones]
        cond = self.bloque_expr(s.where) if s.where is not None else None
        self.emitir("ACTUALIZAR", s.tabla, asignaciones, cond)

    def s_Delete(self, s):
        self.emitir("ELIMINAR", s.tabla, self.bloque_expr(s.where) if s.where is not None else None, None)

    def s_Declare(self, s):
        self.emitir("DECLARAR", s.nombre, s.tipo_dato, self.bloque_expr(s.valor) if s.valor is not None else None)

    def s_Dcl(self, s):
        op = {"GRANT": "OTORGAR", "REVOKE": "REVOCAR", "DENY": "DENEGAR"}[s.op]
        self.emitir(op, s.privilegios, s.tabla, s.usuarios)

    def s_Tcl(self, s):
        op = {"BEGIN": "INICIAR_TRANS", "COMMIT": "CONFIRMAR", "ROLLBACK": "REVERTIR",
              "SAVEPOINT": "PUNTO_GUARDADO"}[s.op]
        self.emitir(op, s.nombre, None, None)

    def columna_def(self, c):
        return {"nombre": c.nombre, "tipo": c.tipo_dato, "no_nulo": c.no_nulo, "pk": c.pk,
                "unico": c.unico, "auto": c.auto,
                "default": self.bloque_expr(c.default) if c.default is not None else None,
                "check": self.bloque_expr(c.check) if c.check is not None else None,
                "referencia": c.referencia}

    def restriccion_def(self, r):
        d = {"tipo": r.tipo, "nombre": r.nombre, "columnas": r.columnas}
        if r.tipo == "FOREIGN KEY":
            d.update(tabla_ref=r.tabla_ref, columnas_ref=r.columnas_ref)
        if r.tipo == "CHECK":
            d["expresion"] = self.bloque_expr(r.expresion)
        return d

    def s_CreateTable(self, s):
        self.emitir("CREAR_TABLA", s.nombre, [self.columna_def(c) for c in s.columnas],
                    [self.restriccion_def(r) for r in s.restricciones])

    def s_CreateView(self, s):
        v = self.nuevo("V")
        self.emitir("DEF_VISTA", s.nombre, None, v)
        r = self.select(s.consulta)
        self.emitir("FIN_VISTA", r, None, v)
        self.emitir("CREAR_VISTA", s.nombre, v, None)

    def s_CreateIndex(self, s):
        self.emitir("CREAR_INDICE", s.nombre, s.tabla, {"columnas": s.columnas, "unico": s.unico})

    def s_CreateObjeto(self, s):
        self.emitir("CREAR_OBJETO", s.tipo_objeto, s.nombre, None)

    def s_CreateRutina(self, s):
        etiqueta = self.nuevo("P")
        self.emitir("DEF_RUTINA", s.nombre, [p.nombre for p in s.parametros], etiqueta)
        if s.tipo_rutina == "FUNCTION":
            self.en_funcion.append(None)
        for interna in s.cuerpo:
            self.sentencia(interna)
        retorno = self.en_funcion.pop() if s.tipo_rutina == "FUNCTION" else None
        self.emitir("FIN_RUTINA", retorno, None, etiqueta)
        if s.tipo_rutina == "TRIGGER":
            self.emitir("CREAR_TRIGGER", s.nombre, s.tabla, etiqueta)
        else:
            self.emitir("CREAR_RUTINA", s.nombre, s.tipo_rutina, etiqueta)

    def s_Alter(self, s):
        for a in s.acciones:
            if a.accion == "AGREGAR_COL":
                self.emitir("ALT_AGREGAR_COL", s.tabla, self.columna_def(a.def_columna), None)
            elif a.accion == "AGREGAR_RESTR":
                self.emitir("ALT_AGREGAR_RESTR", s.tabla, self.restriccion_def(a.restriccion), None)
            elif a.accion == "ELIMINAR_RESTR":
                self.emitir("ALT_ELIMINAR_RESTR", s.tabla, a.nombre, None)
            elif a.accion == "ELIMINAR_COL":
                self.emitir("ALT_ELIMINAR_COL", s.tabla, a.nombre, None)
            elif a.accion == "RENOMBRAR_COL":
                self.emitir("ALT_RENOMBRAR_COL", s.tabla, a.nombre, a.nuevo_nombre)
            else:
                self.emitir("ALT_TIPO_COL", s.tabla, a.nombre, a.tipo_dato)

    def s_Drop(self, s):
        self.emitir("ELIMINAR_OBJETO", s.tipo_objeto, s.nombre, s.modo)

    def s_Truncate(self, s):
        self.emitir("TRUNCAR", s.tabla, None, None)

    def s_RenameTable(self, s):
        self.emitir("RENOMBRAR_TABLA", s.viejo, s.nuevo, None)


# ======================================================================
#  Impresión del código intermedio
# ======================================================================

def tabla_cuadruplos(codigo):
    """Regresa el código intermedio como tabla de texto: No. | OP | ARG1 | ARG2 | RES"""
    filas = []
    nivel = 0
    for i, (op, a1, a2, r) in enumerate(codigo, 1):
        if op in ("FIN_EXPR", "FIN_VISTA", "FIN_RUTINA", "FIN_SUB", "FIN_SENTENCIA"):
            nivel = max(nivel - 1, 0)
        sangria = "  " * nivel
        if op == "SENTENCIA":
            texto = a2 if len(a2) <= 60 else a2[:57] + "..."
            filas.append((str(i), f"SENTENCIA {a1}", texto, "", ""))
        else:
            filas.append((str(i), sangria + op, formatear(a1), formatear(a2), formatear(r)))
        if op in ("DEF_EXPR", "DEF_VISTA", "DEF_RUTINA", "DEF_SUB", "SENTENCIA"):
            nivel += 1

    def corta(s, n):
        return s if len(s) <= n else s[:n - 3] + "..."

    encabezado = ("No.", "OPERADOR", "ARG1", "ARG2", "RESULTADO")
    limites = (5, 24, 36, 46, 30)
    filas = [tuple(corta(c, l) for c, l in zip(f, limites)) for f in filas]
    anchos = [max(len(encabezado[j]), *(len(f[j]) for f in filas)) for j in range(5)]
    linea = "+" + "+".join("-" * (a + 2) for a in anchos) + "+"
    salida = [linea, "| " + " | ".join(h.ljust(a) for h, a in zip(encabezado, anchos)) + " |", linea]
    for f in filas:
        salida.append("| " + " | ".join(c.ljust(a) for c, a in zip(f, anchos)) + " |")
        if f[1].startswith("FIN_SENTENCIA"):
            salida.append(linea)
    return "\n".join(salida)


# ======================================================================
#  Vista en TERCETOS  (operador, operando1, operando2)
# ======================================================================
#  Los tercetos no tienen campo de resultado: un valor intermedio se
#  referencia por el número de la instrucción que lo calcula, (n).
#  Como en el ejemplo de las notas, las columnas y constantes se escriben
#  directamente como operandos y los saltos apuntan a un número de
#  instrucción:
#       W * X + (Y + Z)   ->   1. (*, W, X)  2. (+, Y, Z)  3. (+, (1), (2))

def tercetos_de_bloque(cuerpo):
    definiciones = {}
    for c in cuerpo:
        if c.res is not None and str(c.res).startswith("T"):
            definiciones[c.res] = definiciones.get(c.res, 0) + 1

    operandos = {}   # T# -> texto en línea (columna o constante)
    instrucciones = []
    for c in cuerpo:
        if c.op == "COL" and definiciones.get(c.res) == 1:
            operandos[c.res] = f"{c.arg1}.{c.arg2}" if c.arg1 else c.arg2
        elif c.op == "CONST" and definiciones.get(c.res) == 1:
            operandos[c.res] = formatear(c.arg1)
        else:
            instrucciones.append(c)

    numeros, etiquetas, n = {}, {}, 0
    pendientes = []
    for c in instrucciones:
        if c.op == "ETIQUETA":
            pendientes.append(c.res)
            continue
        n += 1
        for e in pendientes:
            etiquetas[e] = n
        pendientes = []
        if c.res is not None and definiciones.get(c.res) == 1:
            numeros[c.res] = n
    for e in pendientes:
        etiquetas[e] = n + 1

    def ref(x):
        if isinstance(x, list):
            return "[" + ", ".join(ref(v) for v in x) + "]"
        if isinstance(x, dict):
            return "{" + ", ".join(f"{k}: {ref(v) if isinstance(v, list) else formatear(v)}"
                                   for k, v in x.items() if v) + "}"
        if not isinstance(x, str):
            return formatear(x)
        if x in operandos:
            return operandos[x]
        if x in numeros:
            return f"({numeros[x]})"
        if x in etiquetas:
            return f"({etiquetas[x]})"
        return formatear(x)

    filas = []
    for c in instrucciones:
        if c.op == "ETIQUETA":
            continue
        if c.op == "SALTAR_SI_FALSO":
            t = ("saltar si falso", ref(c.arg1), ref(c.res))
        elif c.op == "SALTAR":
            t = ("saltar", "", ref(c.res))
        elif c.op == "=":
            t = ("=", c.res, ref(c.arg1))
        elif c.op == "RETURN":
            t = ("ret", ref(c.arg1), "")
        elif c.op == "PARAM":
            t = ("param", ref(c.arg1), "")
        elif c.op == "CALL":
            t = ("call", c.arg1, str(c.arg2))
        else:
            t = (c.op, ref(c.arg1), ref(c.arg2) if c.arg2 is not None else "")
        filas.append(t)
    def fmt(t):
        op, a, b = t
        if op == "saltar":
            return f"(saltar, , {b})"
        return "(" + ", ".join([op] + [x for x in (a, b) if x != ""]) + ")"

    return [f"{i}. {fmt(t)}" for i, t in enumerate(filas, 1)]


def listado_tercetos(codigo):
    """Tercetos de todos los bloques de expresión, agrupados por sentencia."""
    salida, sentencia = [], None
    i = 0
    while i < len(codigo):
        c = codigo[i]
        if c.op == "SENTENCIA":
            sentencia = c
            salida.append("")
            salida.append(f"Sentencia {c.arg1}: {c.arg2}")
        if c.op == "DEF_EXPR":
            j = i + 1
            while not (codigo[j].op == "FIN_EXPR" and codigo[j].res == c.res):
                j += 1
            lineas = tercetos_de_bloque(codigo[i + 1:j])
            salida.append(f"  {c.res}:")
            salida.extend("     " + l for l in lineas)
            i = j
        i += 1
    return "\n".join(salida).lstrip("\n")
