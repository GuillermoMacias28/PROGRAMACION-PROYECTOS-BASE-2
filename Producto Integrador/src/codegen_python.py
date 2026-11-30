"""
codegen_python.py — Traducción del código intermedio a Python
==============================================================

Recibe la lista de cuádruplos del código intermedio y la traduce, uno a
uno, a instrucciones de Python. La traducción es dirigida por una tabla
(operador -> plantilla):

    (*,   T1, T2, T3)          ->  T3 = rt.mult(T1, T2)
    (COL, e, salario, T1)      ->  T1 = rt.col(f, 'e', 'salario')
    (FILTRAR, R1, E2, R2)      ->  R2 = rt.filtrar(R1, E2)
    (DEF_EXPR, -, -, E2)       ->  def E2(f, ctx=None):
    (SALTAR_SI_FALSO, T4,-,L2) ->  if T4 is True:

Cada sentencia SQL se convierte en una función  sentencia_N()  y al final
se genera la lista SENTENCIAS que el runtime ejecuta en orden.
Las operaciones aritméticas y lógicas se delegan a sql_runtime (rt) para
respetar la semántica de NULL de SQL.
"""

from codegen import Literal


OPS_BINARIOS = {
    "+": "suma", "-": "resta", "*": "mult", "/": "div", "%": "modulo", "||": "concat",
    "==": "igual", "!=": "diferente", ">": "mayor", "<": "menor",
    ">=": "mayor_igual", "<=": "menor_igual",
    "AND": "y", "OR": "o", "LIKE": "como", "ILIKE": "como_i",
}
OPS_UNARIOS = {"NOT": "no", "NEG": "neg", "IS_NULL": "es_nulo", "IS_NOT_NULL": "no_es_nulo"}


def py(valor):
    """Literal de Python para un argumento del cuádruplo."""
    if isinstance(valor, Literal):
        return repr(valor.valor)
    return repr(valor)


def py_columna(c):
    """Definición de columna (dict) -> texto de diccionario Python con funciones sin comillas."""
    partes = [f"'nombre': {c['nombre']!r}", f"'tipo': {c['tipo']!r}"]
    for clave in ("no_nulo", "pk", "unico", "auto"):
        if c.get(clave):
            partes.append(f"'{clave}': True")
    for clave in ("default", "check"):
        if c.get(clave):
            partes.append(f"'{clave}': {c[clave]}")
    if c.get("referencia"):
        partes.append(f"'referencia': {tuple(c['referencia'])!r}")
    return "{" + ", ".join(partes) + "}"


def py_restriccion(r):
    partes = []
    for k, v in r.items():
        if v is None:
            continue
        partes.append(f"{k!r}: {v}" if k == "expresion" else f"{k!r}: {v!r}")
    return "{" + ", ".join(partes) + "}"


class GeneradorPython:

    def __init__(self, nombre_fuente="<fuente>", ruta_src="."):
        self.ruta_src = ruta_src
        self.lineas = []
        self.nivel = 0
        self.params = []           # pila de PARAM para el siguiente CALL
        self.sentencias = []       # [(numero, texto, funcion)]
        self.nombre_fuente = nombre_fuente
        self.abiertos = []         # posiciones de 'def'/'if' para insertar 'pass' si quedan vacíos
        self.saltos = []           # pila de if/else reconstruidos a partir de los saltos

    # ------------------------------------------------------------------

    def linea(self, texto):
        self.lineas.append("    " * self.nivel + texto)

    def abrir(self, texto):
        self.linea(texto)
        self.nivel += 1
        self.abiertos.append(len(self.lineas))

    def cerrar(self):
        inicio = self.abiertos.pop()
        if len(self.lineas) == inicio:        # bloque vacío
            self.linea("pass")
        self.nivel -= 1

    # ------------------------------------------------------------------

    def generar(self, codigo):
        self.lineas = [
            '"""',
            f"Código Python generado automáticamente por el transpilador SQL -> Python",
            f"Archivo fuente: {self.nombre_fuente}",
            "",
            "Cada sentencia SQL se tradujo a una función sentencia_N().",
            "R# = relaciones temporales, E# = bloques de expresión, S# = subconsultas, T# = temporales.",
            "Requiere sql_runtime.py (carpeta src/ del proyecto).",
            '"""',
            "",
            "import os",
            "import sys",
            "",
            "# sql_runtime.py está en la carpeta src/ del proyecto",
            f"sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "
            f"{self.ruta_src!r})))",
            "",
            "import sql_runtime as rt  # noqa: E402",
            "",
        ]
        for cuad in codigo:
            self.traducir(*cuad)

        self.linea("")
        self.linea("SENTENCIAS = [")
        for numero, linea, texto in self.sentencias:
            resumen = texto if len(texto) <= 70 else texto[:67] + "..."
            self.linea(f"    ({numero}, {linea}, {resumen!r}, sentencia_{numero}),")
        self.linea("]")
        self.linea("")
        self.linea("")
        self.linea('if __name__ == "__main__":')
        self.linea("    rt.ejecutar(SENTENCIAS)")
        return "\n".join(self.lineas) + "\n"

    # ------------------------------------------------------------------

    def traducir(self, op, a1, a2, r):
        # ---------------- estructura ----------------
        if op == "SENTENCIA":
            self.linea("")
            self.linea("")
            self.abrir(f"def sentencia_{a1}():")
            self.linea(f'"""{a2.replace(chr(92), chr(92) * 2).replace(chr(34) * 3, chr(39) * 3)}"""')
            self.abiertos[-1] = len(self.lineas)
            self.sentencias.append((a1, r, a2))
            return
        if op == "FIN_SENTENCIA":
            self.cerrar()
            return

        # ---------------- expresiones (tres direcciones) ----------------
        if op == "DEF_EXPR":
            self.abrir(f"def {r}(f, ctx=None):")
            return
        if op == "FIN_EXPR":
            self.cerrar()
            return
        if op == "RETURN":
            self.linea(f"return {a1}")
            return
        if op == "CONST":
            self.linea(f"{r} = {py(a1)}")
            return
        if op == "COL":
            self.linea(f"{r} = rt.col(f, {a1!r}, {a2!r})")
            return
        if op in OPS_BINARIOS:
            self.linea(f"{r} = rt.{OPS_BINARIOS[op]}({a1}, {a2})")
            return
        if op in OPS_UNARIOS:
            self.linea(f"{r} = rt.{OPS_UNARIOS[op]}({a1})")
            return
        if op == "IN_LISTA":
            self.linea(f"{r} = rt.en_lista({a1}, [{', '.join(a2)}])")
            return
        if op == "IN_SUB":
            self.linea(f"{r} = rt.en_relacion({a1}, {a2}(f))")
            return
        if op == "EXISTS":
            self.linea(f"{r} = rt.existe({a1}(f))")
            return
        if op == "ESCALAR":
            self.linea(f"{r} = rt.escalar({a1}(f))")
            return
        if op == "DEF_SUB":
            self.abrir(f"def {r}(exterior):   # subconsulta")
            self.abrir("with rt.fila_exterior(exterior):")
            return
        if op == "FIN_SUB":
            self.linea(f"return {a1}")
            self.cerrar()
            self.cerrar()
            return
        # Control de flujo: Python no tiene "goto", así que el patrón de saltos
        # que genera el CASE se reconstruye como if / else:
        #   SALTAR_SI_FALSO T, L2   ->  if T is True:
        #   SALTAR L1 ; ETIQUETA L2 ->  else:
        #   ETIQUETA L1             ->  (fin del if / else)
        if op == "SALTAR_SI_FALSO":
            self.abrir(f"if {a1} is True:")
            self.saltos.append({"si_falso": r, "fin": None})
            return
        if op == "SALTAR":
            if not self.saltos or self.saltos[-1]["fin"] not in (None, r):
                raise NotImplementedError("salto sin estructura if/else reconocible")
            self.saltos[-1]["fin"] = r
            return
        if op == "ETIQUETA":
            if self.saltos and self.saltos[-1]["si_falso"] == r:
                self.cerrar()
                self.abrir("else:")
                self.saltos[-1]["si_falso"] = None
                return
            cerrados = 0
            while self.saltos and self.saltos[-1]["fin"] == r and self.saltos[-1]["si_falso"] is None:
                self.saltos.pop()
                self.cerrar()
                cerrados += 1
            if not cerrados:
                raise NotImplementedError(f"etiqueta {r} sin salto correspondiente")
            return
        if op == "=":          # asignación
            self.linea(f"{r} = {a1}")
            return
        if op == "PARAM":
            self.params.append(a1)
            return
        if op == "CALL":
            args = self.params[len(self.params) - a2:] if a2 else []
            del self.params[len(self.params) - a2:]
            self.linea(f"{r} = rt.llamar({a1!r}, [{', '.join(args)}])")
            return
        if op.startswith("AGR_"):
            func = op[4:]
            if a1 == "*":
                self.linea(f"{r} = rt.agregar({func!r}, rt.grupo(f), contar_todo=True)")
            else:
                distinto = ", distinto=True" if a2 == "DISTINCT" else ""
                self.linea(f"{r} = rt.agregar({func!r}, [{a1}(x, ctx) for x in rt.grupo(f)]{distinto})")
            return
        if op.startswith("VENTANA_"):
            func = op[8:]
            arg = "None" if a1 == "*" else a1
            orden = ", ".join(f"({b}, {d}, {n})" for b, d, n in a2["orden"])
            self.linea(f"{r} = rt.ventana({func!r}, f, ctx, {arg}, "
                       f"[{', '.join(a2['particion'])}], [{orden}])")
            return

        # ---------------- consultas (álgebra relacional) ----------------
        if op == "SCAN":
            self.linea(f"{r} = rt.escanear({a1!r}, {a2!r})")
            return
        if op == "FILA_VACIA":
            self.linea(f"{r} = [{{}}]")
            return
        if op == "ALIAS":
            self.linea(f"{r} = rt.alias({a1}, {a2!r})")
            return
        if op == "RENOMBRAR_COLS":
            self.linea(f"{r} = rt.renombrar_columnas({a1}, {a2!r})")
            return
        if op == "DEF_CTE":
            self.linea(f"rt.CTES[{r.lower()!r}] = {a1}")
            return
        if op.startswith("JOIN_"):
            izq, der = a1
            self.linea(f"{r} = rt.unir({op[5:]!r}, {izq}, {der}, {a2 or 'None'})")
            return
        if op == "FILTRAR":
            self.linea(f"{r} = rt.filtrar({a1}, {a2})")
            return
        if op == "AGRUPAR":
            self.linea(f"{r} = rt.agrupar({a1}, [{', '.join(a2)}])")
            return
        if op == "PROYECTAR":
            items = ", ".join(f"({n!r}, {e or 'None'})" for n, e in a2)
            self.linea(f"{r} = rt.proyectar({a1}, [{items}])")
            return
        if op == "DISTINTO":
            self.linea(f"{r} = rt.distinto({a1})")
            return
        if op in ("UNION", "UNION_ALL", "INTERSECT", "EXCEPT"):
            self.linea(f"{r} = rt.conjunto({op!r}, {a1}, {a2})")
            return
        if op == "ORDENAR":
            claves = ", ".join(f"({b}, {d}, {n})" for b, d, n in a2)
            self.linea(f"{r} = rt.ordenar({a1}, [{claves}])")
            return
        if op == "LIMITAR":
            cantidad, desplazamiento = a2
            self.linea(f"{r} = rt.limitar({a1}, {cantidad}, {desplazamiento})")
            return
        if op == "MOSTRAR":
            self.linea(f"rt.mostrar({a1})")
            return

        # ---------------- DML ----------------
        if op == "INSERTAR":
            valores = ", ".join(f"{e}({{}})" for e in r)
            self.linea(f"rt.insertar({a1!r}, {a2!r}, [{valores}])")
            return
        if op == "ACTUALIZAR":
            asig = ", ".join(f"({c!r}, {e})" for c, e in a2)
            self.linea(f"rt.actualizar({a1!r}, [{asig}], {r or 'None'})")
            return
        if op == "ELIMINAR":
            self.linea(f"rt.eliminar({a1!r}, {a2 or 'None'})")
            return
        if op == "DECLARAR":
            valor = f"{r}({{}})" if r else "None"
            self.linea(f"rt.declarar({a1!r}, {a2!r}, {valor})")
            return

        # ---------------- DCL ----------------
        if op in ("OTORGAR", "REVOCAR", "DENEGAR"):
            funcion = {"OTORGAR": "otorgar", "REVOCAR": "revocar", "DENEGAR": "denegar"}[op]
            self.linea(f"rt.{funcion}({a1!r}, {a2!r}, {r!r})")
            return

        # ---------------- DDL ----------------
        if op == "CREAR_TABLA":
            self.linea(f"rt.crear_tabla({a1!r}, [")
            for c in a2:
                self.linea(f"    {py_columna(c)},")
            if r:
                self.linea("], [")
                for x in r:
                    self.linea(f"    {py_restriccion(x)},")
            self.linea("])")
            return
        if op == "DEF_VISTA":
            self.abrir(f"def {r}():   # vista {a1}")
            return
        if op == "FIN_VISTA":
            self.linea(f"return {a1}")
            self.cerrar()
            return
        if op == "CREAR_VISTA":
            self.linea(f"rt.crear_vista({a1!r}, {a2})")
            return
        if op == "CREAR_INDICE":
            self.linea(f"rt.crear_indice({a1!r}, {a2!r}, {r['columnas']!r}, unico={r['unico']})")
            return
        if op == "CREAR_OBJETO":
            self.linea(f"rt.crear_objeto({a1!r}, {a2!r})")
            return
        if op == "DEF_RUTINA":
            # Los parámetros y los DECLARE del cuerpo viven en un alcance local
            self.abrir(f"def {r}(*args):   # {a1}")
            self.abrir(f"with rt.alcance_local({a2!r}, args):")
            return
        if op == "FIN_RUTINA":
            if a1:
                self.linea(f"return rt.escalar({a1})")
            self.cerrar()
            self.cerrar()
            return
        if op == "CREAR_RUTINA":
            self.linea(f"rt.crear_procedimiento({a1!r}, {r}, {a2!r})")
            return
        if op == "CREAR_TRIGGER":
            self.linea(f"rt.crear_trigger({a1!r}, {a2!r}, {r})")
            return
        if op == "ALT_AGREGAR_COL":
            self.linea(f"rt.alterar_agregar_columna({a1!r}, {py_columna(a2)})")
            return
        if op == "ALT_AGREGAR_RESTR":
            self.linea(f"rt.alterar_agregar_restriccion({a1!r}, {py_restriccion(a2)})")
            return
        if op == "ALT_ELIMINAR_RESTR":
            self.linea(f"rt.alterar_eliminar_restriccion({a1!r}, {a2!r})")
            return
        if op == "ALT_ELIMINAR_COL":
            self.linea(f"rt.alterar_eliminar_columna({a1!r}, {a2!r})")
            return
        if op == "ALT_RENOMBRAR_COL":
            self.linea(f"rt.alterar_renombrar_columna({a1!r}, {a2!r}, {r!r})")
            return
        if op == "ALT_TIPO_COL":
            self.linea(f"rt.alterar_tipo_columna({a1!r}, {a2!r}, {r!r})")
            return
        if op == "ELIMINAR_OBJETO":
            self.linea(f"rt.eliminar_objeto({a1!r}, {a2!r}, {r!r})")
            return
        if op == "TRUNCAR":
            self.linea(f"rt.truncar({a1!r})")
            return
        if op == "RENOMBRAR_TABLA":
            self.linea(f"rt.renombrar_tabla({a1!r}, {a2!r})")
            return

        # ---------------- TCL ----------------
        if op == "INICIAR_TRANS":
            self.linea(f"rt.iniciar_transaccion({a1!r})")
            return
        if op == "CONFIRMAR":
            self.linea("rt.confirmar()")
            return
        if op == "REVERTIR":
            self.linea(f"rt.revertir({a1!r})")
            return
        if op == "PUNTO_GUARDADO":
            self.linea(f"rt.punto_guardado({a1!r})")
            return

        raise NotImplementedError(f"cuádruplo sin traducción a Python: {op}")
