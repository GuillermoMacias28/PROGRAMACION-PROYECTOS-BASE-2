"""
ast_builder.py — Construcción del AST a partir del árbol de ANTLR
==================================================================

Recorre el árbol de análisis (parse tree) que produce SQLParser y crea los
nodos de ast_nodes.py. Aquí se "limpia" la sintaxis concreta:

    * se descartan paréntesis, comas, AS, BY, ...
    * '!=' se normaliza a '<>'
    * TRUE / FALSE (que la gramática reconoce como identificadores) se
      convierten en literales booleanos
    * se calcula el nombre de cada columna del SELECT
    * se corrige la ambigüedad de BETWEEN de la gramática (ver abajo)
"""

from antlr4 import CommonTokenStream, InputStream

import ast_nodes as A
from SQLLexer import SQLLexer
from SQLParser import SQLParser

P = SQLParser


def _pos(ctx):
    """(línea, columna) donde empieza un contexto o token (columna desde 1)."""
    tok = getattr(ctx, "start", None) or getattr(ctx, "symbol", None) or ctx
    return {"linea": tok.line, "columna": tok.column + 1}


def _quitar_comillas(texto):
    if len(texto) >= 2 and texto[0] in "\"`[" and texto[-1] in "\"`]":
        return texto[1:-1]
    return texto


def _texto_original(ctx):
    entrada = ctx.start.getInputStream()
    return " ".join(entrada.getText(ctx.start.start, ctx.stop.stop).split())


class ConstructorAST:

    def construir(self, arbol):
        sentencias = [self.sentencia(s) for s in arbol.sentencia()]
        return A.Programa([s for s in sentencias if s is not None], linea=1, columna=1)

    # ------------------------------------------------------------------
    #  Sentencias
    # ------------------------------------------------------------------

    def sentencia(self, ctx):
        hijo = ctx.getChild(0)
        if hijo is None or ctx.stop is None:
            return None
        nodo = getattr(self, "s_" + type(hijo).__name__.replace("Context", ""))(hijo)
        if nodo is not None:
            nodo.texto = _texto_original(ctx)
        return nodo

    def s_SelectStatement(self, ctx):
        return A.SentenciaSelect(self.select(ctx), **_pos(ctx))

    def s_InsertStatement(self, ctx):
        columnas = self.ids(ctx.columnaLista()) if ctx.columnaLista() else None
        filas = [[self.expr(e) for e in vl.expresion()] for vl in ctx.valueList()]
        return A.Insert(self.nombre_tabla(ctx.tableName()), columnas, filas, **_pos(ctx))

    def s_UpdateStatement(self, ctx):
        asignaciones = [A.Asignacion(a.IDENTIFICADOR().getText(), self.expr(a.expresion()), **_pos(a))
                        for a in ctx.asignacion()]
        where = self.expr(ctx.whereClause().expresion()) if ctx.whereClause() else None
        return A.Update(self.nombre_tabla(ctx.tableName()), asignaciones, where, **_pos(ctx))

    def s_DeleteStatement(self, ctx):
        where = self.expr(ctx.whereClause().expresion()) if ctx.whereClause() else None
        return A.Delete(self.nombre_tabla(ctx.tableName()), where, **_pos(ctx))

    def s_DeclareStatement(self, ctx):
        valor = self.expr(ctx.expresion()) if ctx.expresion() else None
        return A.Declare(ctx.IDENTIFICADOR().getText(), self.tipo(ctx.tipoDato()), valor, **_pos(ctx))

    def _dcl(self, ctx, op):
        return A.Dcl(op, [p.getText().upper() for p in ctx.privilegio()],
                     self.nombre_tabla(ctx.tableName()), [i.getText() for i in ctx.IDENTIFICADOR()],
                     **_pos(ctx))

    def s_GrantStatement(self, ctx):  return self._dcl(ctx, "GRANT")
    def s_RevokeStatement(self, ctx): return self._dcl(ctx, "REVOKE")
    def s_DenyStatement(self, ctx):   return self._dcl(ctx, "DENY")

    def s_CreateStatement(self, ctx):
        hijo = ctx.getChild(0)
        return getattr(self, "c_" + type(hijo).__name__.replace("Context", ""))(hijo)

    def c_CreateTableStatement(self, ctx):
        columnas, restricciones = [], []
        for el in ctx.tableElement():
            if el.columnDefinition():
                columnas.append(self.def_columna(el.columnDefinition()))
            else:
                restricciones.append(self.restriccion(el.tableConstraint()))
        return A.CreateTable(self.nombre_tabla(ctx.tableName()), columnas, restricciones, **_pos(ctx))

    def c_CreateViewStatement(self, ctx):
        return A.CreateView(self.nombre_tabla(ctx.tableName()), self.select(ctx.selectStatement()), **_pos(ctx))

    def c_CreateIndexStatement(self, ctx):
        return A.CreateIndex(ctx.IDENTIFICADOR().getText(), self.nombre_tabla(ctx.tableName()),
                             self.ids(ctx.columnaLista()), ctx.UNIQUE() is not None, **_pos(ctx))

    def c_CreateDatabaseStatement(self, ctx): return A.CreateObjeto("DATABASE", ctx.IDENTIFICADOR().getText(), **_pos(ctx))
    def c_CreateSchemaStatement(self, ctx):   return A.CreateObjeto("SCHEMA", ctx.IDENTIFICADOR().getText(), **_pos(ctx))
    def c_CreateSequenceStatement(self, ctx): return A.CreateObjeto("SEQUENCE", ctx.IDENTIFICADOR().getText(), **_pos(ctx))
    def c_CreateTypeStatement(self, ctx):     return A.CreateObjeto("TYPE", ctx.IDENTIFICADOR().getText(), **_pos(ctx))

    def _rutina(self, ctx, tipo, tipo_retorno=None, tabla=None):
        parametros = [A.Parametro(p.IDENTIFICADOR().getText(), self.tipo(p.tipoDato()), **_pos(p))
                      for p in getattr(ctx, "parametro", lambda: [])()]
        cuerpo = [s for s in (self.sentencia(s) for s in ctx.sentencia()) if s is not None]
        return A.CreateRutina(tipo, ctx.IDENTIFICADOR().getText(), parametros, tipo_retorno, tabla, cuerpo,
                              **_pos(ctx))

    def c_CreateProcedureStatement(self, ctx):
        return self._rutina(ctx, "PROCEDURE")

    def c_CreateFunctionStatement(self, ctx):
        return self._rutina(ctx, "FUNCTION", tipo_retorno=self.tipo(ctx.tipoDato()))

    def c_CreateTriggerStatement(self, ctx):
        return self._rutina(ctx, "TRIGGER", tabla=self.nombre_tabla(ctx.tableName()))

    def s_AlterStatement(self, ctx):
        acciones = []
        for a in ctx.alterAction():
            ids = [i.getText() for i in a.IDENTIFICADOR()]
            pos = _pos(a)
            if a.ADD() and a.columnDefinition():
                acciones.append(A.AccionAlter("AGREGAR_COL", def_columna=self.def_columna(a.columnDefinition()), **pos))
            elif a.ADD():
                acciones.append(A.AccionAlter("AGREGAR_RESTR", restriccion=self.restriccion(a.tableConstraint()), **pos))
            elif a.DROP() and a.CONSTRAINT():
                acciones.append(A.AccionAlter("ELIMINAR_RESTR", nombre=ids[0], **pos))
            elif a.DROP():
                acciones.append(A.AccionAlter("ELIMINAR_COL", nombre=ids[0], **pos))
            elif a.RENAME():
                acciones.append(A.AccionAlter("RENOMBRAR_COL", nombre=ids[0], nuevo_nombre=ids[1], **pos))
            else:
                acciones.append(A.AccionAlter("TIPO_COL", nombre=ids[0], tipo_dato=self.tipo(a.tipoDato()), **pos))
        return A.Alter(self.nombre_tabla(ctx.tableName()), acciones, **_pos(ctx))

    def s_DropStatement(self, ctx):
        modo = "CASCADE" if ctx.CASCADE() else ("RESTRICT" if ctx.RESTRICT() else None)
        return A.Drop(ctx.getChild(1).getText().upper(), ctx.IDENTIFICADOR().getText(), modo, **_pos(ctx))

    def s_TruncateStatement(self, ctx):
        return A.Truncate(self.nombre_tabla(ctx.tableName()), **_pos(ctx))

    def s_RenameStatement(self, ctx):
        return A.RenameTable(self.nombre_tabla(ctx.tableName(0)), self.nombre_tabla(ctx.tableName(1)), **_pos(ctx))

    def s_BeginStatement(self, ctx):
        return A.Tcl("BEGIN", ctx.IDENTIFICADOR().getText() if ctx.IDENTIFICADOR() else None, **_pos(ctx))

    def s_CommitStatement(self, ctx):
        return A.Tcl("COMMIT", **_pos(ctx))

    def s_RollbackStatement(self, ctx):
        return A.Tcl("ROLLBACK", ctx.IDENTIFICADOR().getText() if ctx.IDENTIFICADOR() else None, **_pos(ctx))

    def s_SavepointStatement(self, ctx):
        return A.Tcl("SAVEPOINT", ctx.IDENTIFICADOR().getText(), **_pos(ctx))

    # ------------------------------------------------------------------
    #  Piezas de DDL
    # ------------------------------------------------------------------

    @staticmethod
    def ids(ctx):
        return [i.getText() for i in ctx.IDENTIFICADOR()]

    @staticmethod
    def nombre_tabla(ctx):
        """tableName : (esquema PUNTO)? tabla  -> se usa el nombre de la tabla."""
        return ctx.IDENTIFICADOR()[-1].getText()

    @staticmethod
    def tipo(ctx):
        return ctx.getText().upper()

    def def_columna(self, ctx):
        col = A.DefColumna(ctx.IDENTIFICADOR().getText(), self.tipo(ctx.tipoDato()), **_pos(ctx))
        for r in ctx.columnConstraint():
            if r.NOT():
                col.no_nulo = True
            elif r.PRIMARY():
                col.pk = True
            elif r.UNIQUE():
                col.unico = True
            elif r.AUTO_INCREMENT():
                col.auto = True
            elif r.DEFAULT():
                col.default = self.expr(r.expresion())
            elif r.CHECK():
                col.check = self.expr(r.expresion())
            elif r.REFERENCES():
                col.referencia = (self.nombre_tabla(r.tableName()),
                                  r.IDENTIFICADOR().getText() if r.IDENTIFICADOR() else None)
        return col

    def restriccion(self, ctx):
        nombre = ctx.IDENTIFICADOR().getText() if ctx.IDENTIFICADOR() else None
        listas = [self.ids(cl) for cl in ctx.columnaLista()]
        pos = _pos(ctx)
        if ctx.PRIMARY():
            return A.Restriccion("PRIMARY KEY", nombre, listas[0], **pos)
        if ctx.FOREIGN():
            return A.Restriccion("FOREIGN KEY", nombre, listas[0], self.nombre_tabla(ctx.tableName()),
                                 listas[1], **pos)
        if ctx.UNIQUE():
            return A.Restriccion("UNIQUE", nombre, listas[0], **pos)
        return A.Restriccion("CHECK", nombre, expresion=self.expr(ctx.expresion()), **pos)

    # ------------------------------------------------------------------
    #  SELECT
    # ------------------------------------------------------------------

    def select(self, ctx):
        ctes = []
        if ctx.withClause():
            for c in ctx.withClause().cteDefinition():
                columnas = self.ids(c.columnaLista()) if c.columnaLista() else []
                ctes.append(A.CTE(c.nombre.text, columnas, self.select(c.selectStatement()), **_pos(c)))
        consultas = [self.consulta(q) for q in ctx.querySpecification()]
        operadores = []
        for op in ctx.setOperator():
            if op.UNION():
                operadores.append("UNION_ALL" if op.ALL() else "UNION")
            else:
                operadores.append("INTERSECT" if op.INTERSECT() else "EXCEPT")
        orden = [self.item_orden(o) for o in ctx.orderByClause().orderItem()] if ctx.orderByClause() else []
        limite, desplazamiento = None, 0
        if ctx.limitOffsetClause():
            lim = ctx.limitOffsetClause()
            numeros = [int(n.getText()) for n in lim.NUMERO_ENTERO()]
            if lim.LIMIT():
                limite = numeros[0]
                desplazamiento = numeros[1] if len(numeros) > 1 else 0
            else:
                desplazamiento = numeros[0]
                limite = numeros[1] if len(numeros) > 1 else None
        return A.Select(consultas, operadores, ctes, orden, limite, desplazamiento, **_pos(ctx))

    def item_orden(self, ctx):
        nulos = (ctx.FIRST() is not None) if ctx.NULLS() else None
        return A.ItemOrden(self.expr(ctx.expresion()), ctx.DESC() is not None, nulos, **_pos(ctx))

    def consulta(self, ctx):
        items = []
        for posicion, item in enumerate(ctx.selectList().selectItem(), 1):
            if isinstance(item, P.ItemTodasColumnasContext):
                items.append(A.ItemSelect(None, None, "*", **_pos(item)))
                continue
            e_ctx = item.expresion()
            alias = _quitar_comillas(item.alias().getText()) if item.alias() else None
            if alias:
                nombre = alias
            elif isinstance(e_ctx, P.ExprColumnaContext):
                ref = e_ctx.columnaReferencia()
                nombre = _quitar_comillas(ref.getChild(ref.getChildCount() - 1).getText())
            elif isinstance(e_ctx, P.ExprFuncionContext):
                nombre = e_ctx.functionCall().nombreFuncion().getText().lower()   # como PostgreSQL: count, sum...
            elif isinstance(e_ctx, P.ExprCaseContext):
                nombre = "case"
            else:
                nombre = f"columna_{posicion}"
            items.append(A.ItemSelect(self.expr(e_ctx), alias, nombre, **_pos(item)))

        desde = []
        if ctx.fromClause():
            for fuente in ctx.fromClause().tableSource():
                nodo = self.tabla_primaria(fuente.tablePrimary())
                for jp in fuente.joinPart():
                    if jp.LEFT():
                        tipo = "LEFT"
                    elif jp.RIGHT():
                        tipo = "RIGHT"
                    elif jp.FULL():
                        tipo = "FULL"
                    elif jp.CROSS():
                        tipo = "CROSS"
                    else:
                        tipo = "INNER"
                    cond = self.expr(jp.expresion()) if jp.expresion() else None
                    nodo = A.Join(tipo, nodo, self.tabla_primaria(jp.tablePrimary()), cond, **_pos(jp))
                desde.append(nodo)

        return A.Consulta(
            items, desde,
            where=self.expr(ctx.whereClause().expresion()) if ctx.whereClause() else None,
            group_by=[self.expr(e) for e in ctx.groupByClause().expresion()] if ctx.groupByClause() else [],
            having=self.expr(ctx.havingClause().expresion()) if ctx.havingClause() else None,
            distinto=ctx.DISTINCT() is not None,
            top=int(ctx.NUMERO_ENTERO().getText()) if ctx.TOP() else None,
            **_pos(ctx))

    def tabla_primaria(self, ctx):
        alias = _quitar_comillas(ctx.alias().getText()) if ctx.alias() else None
        if isinstance(ctx, P.TablaSimpleContext):
            return A.TablaRef(self.nombre_tabla(ctx.tableName()), alias, **_pos(ctx))
        return A.TablaDerivada(self.select(ctx.selectStatement()), alias, **_pos(ctx))

    # ------------------------------------------------------------------
    #  Expresiones
    # ------------------------------------------------------------------

    def expr(self, ctx):
        return self._expr(reparar_between(ctx))

    def _expr(self, ctx):
        pos = _pos(ctx)

        if isinstance(ctx, P.ExprParenContext):
            return self._expr(ctx.expresion())

        if isinstance(ctx, P.ExprLiteralContext):
            lit = ctx.literal()
            if lit.NUMERO_ENTERO():
                valor = int(lit.getText())
            elif lit.NUMERO_DECIMAL():
                valor = float(lit.getText())
            elif lit.CADENA_TEXTO():
                valor = lit.getText()[1:-1].replace("''", "'")
            else:
                valor = None
            return A.Literal(valor, **pos)

        if isinstance(ctx, P.ExprColumnaContext):
            ref = ctx.columnaReferencia()
            ids = [i.getText() for i in ref.IDENTIFICADOR()]
            if ref.IDENTIFICADOR_QUOTED():
                ids.append(_quitar_comillas(ref.IDENTIFICADOR_QUOTED().getText()))
            tabla = ids[0] if len(ids) == 2 else None
            nombre = ids[-1]
            if tabla is None and nombre.upper() in ("TRUE", "FALSE"):
                return A.Literal(nombre.upper() == "TRUE", **pos)
            return A.Columna(tabla, nombre, **pos)

        if isinstance(ctx, P.ExprUnarioContext):
            interior = self._expr(ctx.expresion())
            return A.Unaria("-", interior, **pos) if ctx.RESTA() else interior

        if isinstance(ctx, (P.ExprMulDivContext, P.ExprAddSubContext, P.ExprConcatContext,
                            P.ExprComparacionContext)):
            op = ctx.getChild(1).getText()
            op = "<>" if op == "!=" else op
            return A.Binaria(op, self._expr(ctx.expresion(0)), self._expr(ctx.expresion(1)),
                             **_pos(ctx.getChild(1)))

        if isinstance(ctx, (P.ExprAndContext, P.ExprOrContext)):
            op = "AND" if isinstance(ctx, P.ExprAndContext) else "OR"
            return A.Binaria(op, self._expr(ctx.expresion(0)), self._expr(ctx.expresion(1)),
                             **_pos(ctx.getChild(1)))

        if isinstance(ctx, P.ExprNotContext):
            return A.Unaria("NOT", self._expr(ctx.expresion()), **pos)

        if isinstance(ctx, P.ExprBetweenContext):
            return A.Between(self._expr(ctx.expresion(0)), self._expr(ctx.expresion(1)),
                             self._expr(ctx.expresion(2)), ctx.NOT() is not None, **pos)

        if isinstance(ctx, P.ExprInContext):
            e = self._expr(ctx.expresion(0))
            if ctx.selectStatement():
                return A.InSubconsulta(e, self.select(ctx.selectStatement()), ctx.NOT() is not None, **pos)
            return A.InLista(e, [self._expr(x) for x in ctx.expresion()[1:]], ctx.NOT() is not None, **pos)

        if isinstance(ctx, (P.ExprLikeContext, P.ExprILikeContext)):
            return A.Like(self._expr(ctx.expresion(0)), self._expr(ctx.expresion(1)), ctx.NOT() is not None,
                          isinstance(ctx, P.ExprILikeContext), **pos)

        if isinstance(ctx, P.ExprIsNullContext):
            return A.EsNulo(self._expr(ctx.expresion()), ctx.NOT() is not None, **pos)

        if isinstance(ctx, P.ExprSubqueryContext):
            return A.SubconsultaEscalar(self.select(ctx.selectStatement()), **pos)

        if isinstance(ctx, P.ExprExistsContext):
            return A.Exists(self.select(ctx.selectStatement()), **pos)

        if isinstance(ctx, P.ExprCaseContext):
            return self.case(ctx.caseExpression())

        if isinstance(ctx, P.ExprFuncionContext):
            return self.funcion(ctx.functionCall())

        raise NotImplementedError(f"expresión no soportada: {type(ctx).__name__}")

    def case(self, ctx):
        exprs = ctx.expresion()
        n_when = len(ctx.WHEN())
        tiene_base = len(exprs) > 2 * n_when + (1 if ctx.ELSE() else 0)
        i = 1 if tiene_base else 0
        base = self._expr(exprs[0]) if tiene_base else None
        casos = []
        for _ in range(n_when):
            casos.append((self._expr(exprs[i]), self._expr(exprs[i + 1])))
            i += 2
        otro = self._expr(exprs[-1]) if ctx.ELSE() else None
        return A.Case(base, casos, otro, **_pos(ctx))

    def funcion(self, ctx):
        args = ctx.argumentos()
        estrella = args is not None and args.MULT() is not None
        lista = [] if args is None or estrella else [self._expr(e) for e in args.expresion()]
        ventana = None
        if ctx.overClause():
            over = ctx.overClause()
            ventana = A.Ventana([self._expr(e) for e in over.expresion()],
                                [A.ItemOrden(self._expr(o.expresion()), o.DESC() is not None,
                                             (o.FIRST() is not None) if o.NULLS() else None, **_pos(o))
                                 for o in over.orderItem()], **_pos(over))
        return A.LlamadaFuncion(ctx.nombreFuncion().getText().upper(), lista, estrella,
                                ctx.DISTINCT() is not None, ventana, **_pos(ctx))


# ======================================================================
#  Reparación de la ambigüedad de BETWEEN
# ======================================================================
#  En SQL.g4 la alternativa  expresion BETWEEN expresion AND_KW expresion
#  permite que el límite inferior sea cualquier expresión, así que en
#      salario BETWEEN 1 AND 5 AND nombre LIKE 'P%'
#  ANTLR puede tomar "1 AND 5" como un AND lógico y armar mal el árbol.
#  Se detecta comparando el árbol con los tokens; si no coinciden se
#  encierra "x BETWEEN a AND b" entre paréntesis y se vuelve a analizar la
#  expresión (dentro de paréntesis solo hay una interpretación válida).

_FIN_LIMITE = {"AND_KW", "OR_KW", "NOT", "BETWEEN", "IN_KW", "LIKE", "ILIKE", "IS",
               "THEN", "WHEN", "ELSE", "END_KW", "COMA", "PAREN_DER", "PUNTO_COMA",
               "IGUAL", "DIFERENTE", "MAYOR", "MENOR", "MAYOR_IGUAL", "MENOR_IGUAL",
               "AS", "FROM", "WHERE", "GROUP", "HAVING", "ORDER", "LIMIT", "ASC", "DESC",
               "UNION", "INTERSECT", "EXCEPT", "ON", "JOIN", "INNER", "LEFT", "RIGHT",
               "FULL", "CROSS", "EOF"}


def _tipo_token(tok):
    return "EOF" if tok.type == -1 else SQLLexer.symbolicNames[tok.type]


def _fin_limite(tokens, i):
    nivel, ultimo = 0, i - 1
    while i < len(tokens.tokens):
        tok = tokens.get(i)
        tipo = _tipo_token(tok)
        if tok.channel != 0:
            i += 1
            continue
        if nivel == 0 and tipo in _FIN_LIMITE:
            break
        if tipo in ("PAREN_IZQ", "CASE"):
            nivel += 1
        elif tipo in ("PAREN_DER", "END_KW"):
            nivel -= 1
        ultimo = i
        i += 1
    return ultimo


def _between_mal_formado(ctx):
    if isinstance(ctx, P.ExprBetweenContext):
        tokens = ctx.parser.getTokenStream()
        fin_bajo = _fin_limite(tokens, ctx.BETWEEN().symbol.tokenIndex + 1)
        j = fin_bajo + 1
        while tokens.get(j).channel != 0:
            j += 1
        fin_alto = _fin_limite(tokens, j + 1)
        if ctx.expresion(1).stop.tokenIndex != fin_bajo or ctx.expresion(2).stop.tokenIndex != fin_alto:
            return ctx, fin_alto
    for k in range(ctx.getChildCount()):
        hijo = ctx.getChild(k)
        if hasattr(hijo, "getChildCount") and not isinstance(hijo, P.SelectStatementContext):
            encontrado = _between_mal_formado(hijo)
            if encontrado:
                return encontrado
    return None


def reparar_between(ctx):
    for _ in range(20):
        encontrado = _between_mal_formado(ctx)
        if not encontrado:
            return ctx
        between, fin_alto = encontrado
        tokens = between.parser.getTokenStream()
        texto = ctx.start.getInputStream().getText(0, ctx.stop.stop)
        ini = between.expresion(0).start.start
        fin = tokens.get(fin_alto).stop
        nuevo = texto[:ini] + "(" + texto[ini:fin + 1] + ")" + texto[fin + 1:]
        # Lo previo a la expresión se cambia por espacios para conservar líneas y columnas
        fuente = "".join(c if c == "\n" else " " for c in nuevo[:ctx.start.start]) + nuevo[ctx.start.start:]
        parser = SQLParser(CommonTokenStream(SQLLexer(InputStream(fuente))))
        parser.removeErrorListeners()
        ctx = parser.expresion()
    return ctx
