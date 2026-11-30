"""
sql_runtime.py
---------------
Biblioteca de soporte en tiempo de ejecución para el código Python que
genera el transpilador SQL -> Python.

El código generado no "habla" SQL: llama a estas funciones para
manipular una base de datos en memoria.

    * Una tabla es un diccionario con su esquema y una lista de filas.
    * Una fila es un diccionario  {columna: valor}.
    * Una relación (resultado intermedio R1, R2, ...) es una lista de filas.

Las llaves de las filas se guardan en minúsculas (SQL no distingue
mayúsculas en identificadores). Al escanear una tabla con alias `e`
cada fila tiene la llave sin calificar ('salario') y la calificada
('e.salario'), así funcionan ambas formas de referencia.

Se implementa la lógica de tres valores de SQL: cualquier operación con
NULL (None) produce NULL, y WHERE/ON/HAVING solo conservan las filas
cuya condición es exactamente True.
"""

import copy
import datetime
import functools
import math
import re


class ErrorSQL(Exception):
    """Error semántico o de ejecución detectado al correr el SQL traducido."""


# ======================================================================
#  Estado global de la "base de datos" en memoria
# ======================================================================

BD = {
    "tablas": {},          # nombre -> {"nombre", "columnas", "restricciones", "filas", "auto"}
    "vistas": {},          # nombre -> función que regresa una relación
    "indices": {},         # nombre -> {"tabla", "columnas", "unico"}
    "objetos": {},         # (tipo, nombre) -> {}   DATABASE, SCHEMA, SEQUENCE, TYPE
    "procedimientos": {},  # nombre -> {"tipo", "funcion"}
    "triggers": {},        # nombre -> {"tabla", "funcion"}
    "permisos": {},        # (usuario, tabla) -> {"otorgados": set(), "denegados": set()}
}
VARS = {}       # variables GLOBALES creadas con DECLARE
LOCALES = []    # pila de alcances locales (parámetros y DECLARE dentro de FUNCTION/PROCEDURE)
CTES = {}       # relaciones definidas con WITH (válidas durante una sentencia)
EXTERIOR = []   # filas de las consultas externas (para subconsultas correlacionadas)
_TRANS = []     # pila de puntos de restauración [(nombre, copia_del_estado)]


def _n(nombre):
    return nombre.lower() if isinstance(nombre, str) else nombre


def visibles(fila):
    """Columnas que se muestran (sin las llaves internas '__...')."""
    return {k: v for k, v in fila.items() if not k.startswith("__")}


# ======================================================================
#  Acceso a columnas y variables
# ======================================================================

_FALTA = object()


def col(fila, tabla, nombre):
    """Busca una columna en la fila (y en sus filas de origen), luego en las variables."""
    llave = f"{_n(tabla)}.{_n(nombre)}" if tabla else _n(nombre)
    actual = fila
    while actual is not None:
        if llave in actual:
            return actual[llave]
        actual = actual.get("__fuente__")
    for externa in reversed(EXTERIOR):      # subconsulta correlacionada
        actual = externa
        while actual is not None:
            if llave in actual:
                return actual[llave]
            actual = actual.get("__fuente__")
    if not tabla:
        for alcance in reversed(LOCALES):       # primero las variables locales...
            if llave in alcance:
                return alcance[llave]
        if llave in VARS:                       # ...y después las globales
            return VARS[llave]
    raise ErrorSQL(f"columna o variable desconocida: '{llave}'")


class fila_exterior:
    """Contexto 'with': durante una subconsulta, la fila de la consulta externa queda visible."""
    def __init__(self, fila):
        self.fila = fila

    def __enter__(self):
        EXTERIOR.append(self.fila)

    def __exit__(self, *_):
        EXTERIOR.pop()


def grupo(fila):
    """Regresa las filas del grupo al que pertenece la fila (GROUP BY)."""
    actual = fila
    while actual is not None:
        if "__grupo__" in actual:
            return actual["__grupo__"]
        actual = actual.get("__fuente__")
    return [fila]


# ======================================================================
#  Operadores con semántica de NULL
# ======================================================================

def _nulo(*vals):
    return any(v is None for v in vals)


def _num(v):
    if isinstance(v, bool):
        return int(v)
    if isinstance(v, str):
        try:
            return int(v)
        except ValueError:
            try:
                return float(v)
            except ValueError:
                raise ErrorSQL(f"no se puede usar '{v}' como número")
    return v


def _redondear(v):
    # Evita resultados como 49500.00000000001 al operar con decimales
    if isinstance(v, float):
        return round(v, 10)
    return v


def suma(a, b):
    return None if _nulo(a, b) else _redondear(_num(a) + _num(b))


def resta(a, b):
    return None if _nulo(a, b) else _redondear(_num(a) - _num(b))


def mult(a, b):
    return None if _nulo(a, b) else _redondear(_num(a) * _num(b))


def div(a, b):
    if _nulo(a, b):
        return None
    a, b = _num(a), _num(b)
    if b == 0:
        raise ErrorSQL("división entre cero")
    if isinstance(a, int) and isinstance(b, int):
        return int(a / b)          # división entera de SQL (trunca hacia cero)
    return _redondear(a / b)


def modulo(a, b):
    if _nulo(a, b):
        return None
    if _num(b) == 0:
        raise ErrorSQL("división entre cero")
    return math.fmod(_num(a), _num(b)) if isinstance(_num(a), float) else _num(a) % _num(b)


def neg(a):
    return None if a is None else -_num(a)


def concat(a, b):
    return None if _nulo(a, b) else f"{_texto(a)}{_texto(b)}"


def _texto(v):
    if isinstance(v, bool):
        return "TRUE" if v else "FALSE"
    return str(v)


def _comparables(a, b):
    if isinstance(a, (int, float)) and isinstance(b, str) or isinstance(a, str) and isinstance(b, (int, float)):
        try:
            return _num(a), _num(b)
        except ErrorSQL:
            return str(a), str(b)
    return a, b


def _cmp(a, b, f):
    if _nulo(a, b):
        return None
    a, b = _comparables(a, b)
    try:
        return f(a, b)
    except TypeError:
        return f(str(a), str(b))


def igual(a, b):       return _cmp(a, b, lambda x, y: x == y)
def diferente(a, b):   return _cmp(a, b, lambda x, y: x != y)
def mayor(a, b):       return _cmp(a, b, lambda x, y: x > y)
def menor(a, b):       return _cmp(a, b, lambda x, y: x < y)
def mayor_igual(a, b): return _cmp(a, b, lambda x, y: x >= y)
def menor_igual(a, b): return _cmp(a, b, lambda x, y: x <= y)


def y(a, b):
    """AND de tres valores."""
    if a is False or b is False:
        return False
    if a is None or b is None:
        return None
    return bool(a) and bool(b)


def o(a, b):
    """OR de tres valores."""
    if a is True or b is True:
        return True
    if a is None or b is None:
        return None
    return bool(a) or bool(b)


def no(a):
    return None if a is None else not a


def es_nulo(a):
    return a is None


def no_es_nulo(a):
    return a is not None


def _patron_like(patron, banderas=0):
    regex = ""
    for c in str(patron):
        if c == "%":
            regex += ".*"
        elif c == "_":
            regex += "."
        else:
            regex += re.escape(c)
    return re.compile(f"^{regex}$", banderas | re.DOTALL)


def como(a, patron):
    if _nulo(a, patron):
        return None
    return bool(_patron_like(patron).match(str(a)))


def como_i(a, patron):
    if _nulo(a, patron):
        return None
    return bool(_patron_like(patron, re.IGNORECASE).match(str(a)))


def en_lista(a, valores):
    if a is None:
        return None
    hubo_nulo = False
    for v in valores:
        r = igual(a, v)
        if r is True:
            return True
        if r is None:
            hubo_nulo = True
    return None if hubo_nulo else False


def _primera_columna(relacion):
    valores = []
    for fila in relacion:
        vis = list(visibles(fila).values())
        if len(vis) != 1:
            raise ErrorSQL("la subconsulta debe regresar exactamente una columna")
        valores.append(vis[0])
    return valores


def en_relacion(a, relacion):
    return en_lista(a, _primera_columna(relacion))


def existe(relacion):
    return len(relacion) > 0


def escalar(relacion):
    valores = _primera_columna(relacion)
    if len(valores) > 1:
        raise ErrorSQL("una subconsulta escalar regresó más de una fila")
    return valores[0] if valores else None


# ======================================================================
#  Funciones escalares, de agregado y de ventana
# ======================================================================

def llamar(nombre, args):
    nombre = nombre.upper()
    if nombre == "COALESCE":
        return next((a for a in args if a is not None), None)
    if nombre == "NULLIF":
        return None if igual(args[0], args[1]) is True else args[0]
    if nombre == "NOW":
        return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    if nombre == "CONCAT":
        return "".join(_texto(a) for a in args if a is not None)
    if nombre == "CAST":
        return args[0]
    if nombre in ("UPPER", "LOWER", "LENGTH", "TRIM", "SUBSTR", "ROUND",
                  "ABS", "FLOOR", "CEIL"):
        if args[0] is None:
            return None
        x = args[0]
        if nombre == "UPPER":  return str(x).upper()
        if nombre == "LOWER":  return str(x).lower()
        if nombre == "LENGTH": return len(str(x))
        if nombre == "TRIM":   return str(x).strip()
        if nombre == "SUBSTR":
            inicio = int(args[1]) - 1 if len(args) > 1 else 0
            largo = int(args[2]) if len(args) > 2 else None
            s = str(x)[max(inicio, 0):]
            return s if largo is None else s[:largo]
        if nombre == "ROUND":  return round(_num(x), int(args[1]) if len(args) > 1 else 0)
        if nombre == "ABS":    return abs(_num(x))
        if nombre == "FLOOR":  return math.floor(_num(x))
        if nombre == "CEIL":   return math.ceil(_num(x))
    # Función definida por el usuario con CREATE FUNCTION
    proc = BD["procedimientos"].get(_n(nombre))
    if proc:
        return proc["funcion"](*args)
    raise ErrorSQL(f"función desconocida: {nombre}")


def agregar(nombre, valores, distinto=False, contar_todo=False):
    """COUNT, SUM, AVG, MAX, MIN sobre los valores de un grupo."""
    nombre = nombre.upper()
    if contar_todo:                       # COUNT(*)
        return len(valores)
    vals = [v for v in valores if v is not None]
    if distinto:
        unicos = []
        for v in vals:
            if v not in unicos:
                unicos.append(v)
        vals = unicos
    if nombre == "COUNT":
        return len(vals)
    if not vals:
        return None
    if nombre == "SUM":
        return _redondear(sum(_num(v) for v in vals))
    if nombre == "AVG":
        return _redondear(sum(_num(v) for v in vals) / len(vals))
    if nombre == "MAX":
        return max(vals)
    if nombre == "MIN":
        return min(vals)
    raise ErrorSQL(f"función de agregado desconocida: {nombre}")


def ventana(nombre, fila, contexto, arg, particion, orden):
    """Funciones con OVER (PARTITION BY ... ORDER BY ...)."""
    nombre = nombre.upper()
    contexto = contexto if contexto is not None else [fila]
    llave = tuple(p(fila, contexto) for p in particion)
    part = [x for x in contexto if tuple(p(x, contexto) for p in particion) == llave]
    if orden:
        part = ordenar(part, orden, contexto)
    if nombre in ("ROW_NUMBER", "RANK", "DENSE_RANK"):
        pos = next(i for i, x in enumerate(part) if x is fila)
        if nombre == "ROW_NUMBER":
            return pos + 1
        claves = [tuple(e(x, contexto) for e, _, _ in orden) for x in part]
        if nombre == "RANK":
            return claves.index(claves[pos]) + 1
        distintos = []
        for c in claves:
            if c not in distintos:
                distintos.append(c)
        return distintos.index(claves[pos]) + 1
    if orden:   # agregado acumulado: desde el inicio de la partición hasta la fila actual
        pos = next(i for i, x in enumerate(part) if x is fila)
        part = part[:pos + 1]
    if arg is None:
        return agregar(nombre, part, contar_todo=True)
    return agregar(nombre, [arg(x, contexto) for x in part])


# ======================================================================
#  Operadores relacionales (los usa el código de las consultas)
# ======================================================================

def escanear(nombre, alias=None):
    """SCAN: lee una CTE, vista o tabla y califica sus columnas con el alias."""
    llave = _n(nombre)
    if llave in CTES:
        origen = [visibles(f) for f in CTES[llave]]
    elif llave in BD["vistas"]:
        origen = [visibles(f) for f in BD["vistas"][llave]()]
    elif llave in BD["tablas"]:
        origen = BD["tablas"][llave]["filas"]
    else:
        raise ErrorSQL(f"la tabla '{nombre}' no existe")
    return [_calificar(f, alias or nombre) for f in origen]


def _calificar(fila, alias):
    alias = _n(alias)
    nueva = {}
    for k, v in fila.items():
        base = k.split(".")[-1]
        nueva[base] = v
        nueva[f"{alias}.{base}"] = v
    return nueva


def alias(relacion, nombre):
    """(SELECT ...) AS nombre"""
    return [_calificar(visibles(f), nombre) for f in relacion]


def renombrar_columnas(relacion, columnas):
    """WITH nombre(col1, col2) AS (...)"""
    res = []
    for f in relacion:
        vals = list(visibles(f).values())
        res.append({_n(c): v for c, v in zip(columnas, vals)})
    return res


def filtrar(relacion, condicion):
    """WHERE / HAVING: solo pasan las filas cuya condición es exactamente TRUE."""
    return [f for f in relacion if condicion(f, relacion) is True]


def unir(tipo, izq, der, condicion=None):
    """JOIN por ciclos anidados (nested loop join)."""
    tipo = tipo.upper()
    llaves_izq = list(izq[0].keys()) if izq else []
    llaves_der = list(der[0].keys()) if der else []
    resultado = []
    der_usadas = set()
    for a in izq:
        hubo = False
        for j, b in enumerate(der):
            combinada = {**a, **b}
            if tipo == "CROSS" or condicion is None or condicion(combinada, None) is True:
                resultado.append(combinada)
                hubo = True
                der_usadas.add(j)
        if not hubo and tipo in ("LEFT", "FULL"):
            resultado.append({**a, **{k: None for k in llaves_der if k not in a}})
    if tipo in ("RIGHT", "FULL"):
        for j, b in enumerate(der):
            if j not in der_usadas:
                resultado.append({**{k: None for k in llaves_izq}, **b})
    return resultado


def agrupar(relacion, claves):
    """GROUP BY: cada grupo se representa con su primera fila + la lista '__grupo__'."""
    if not claves:   # agregado sin GROUP BY: todo es un solo grupo
        rep = dict(relacion[0]) if relacion else {}
        rep["__grupo__"] = list(relacion)
        return [rep]
    grupos = {}
    for f in relacion:
        llave = tuple(_hashable(c(f, relacion)) for c in claves)
        grupos.setdefault(llave, []).append(f)
    resultado = []
    for filas in grupos.values():
        rep = dict(filas[0])
        rep["__grupo__"] = filas
        resultado.append(rep)
    return resultado


def _hashable(v):
    return v if not isinstance(v, (list, dict)) else str(v)


def proyectar(relacion, columnas):
    """SELECT lista: calcula cada columna de salida. '*' copia las columnas sin calificar."""
    resultado = []
    for f in relacion:
        nueva = {}
        for nombre, expr in columnas:
            if nombre == "*":
                for k, v in f.items():
                    if "." not in k and not k.startswith("__"):
                        nueva[k] = v
            elif nombre.endswith(".*"):
                pref = nombre[:-1]
                for k, v in f.items():
                    if k.startswith(pref):
                        nueva[k[len(pref):]] = v
            else:
                nueva[_n(nombre)] = expr(f, relacion)
        nueva["__fuente__"] = f      # permite ORDER BY sobre columnas no proyectadas
        resultado.append(nueva)
    return resultado


def distinto(relacion):
    vistos, resultado = [], []
    for f in relacion:
        clave = tuple(visibles(f).values())
        if clave not in vistos:
            vistos.append(clave)
            resultado.append(f)
    return resultado


def conjunto(operacion, r1, r2):
    """UNION, UNION ALL, INTERSECT, EXCEPT (por posición de columna)."""
    nombres = list(visibles(r1[0]).keys()) if r1 else (list(visibles(r2[0]).keys()) if r2 else [])
    t1 = [tuple(visibles(f).values()) for f in r1]
    t2 = [tuple(visibles(f).values()) for f in r2]
    if t1 and t2 and len(t1[0]) != len(t2[0]):
        raise ErrorSQL(f"{operacion}: las consultas tienen distinto número de columnas")
    operacion = operacion.upper()
    if operacion == "UNION_ALL":
        filas = t1 + t2
    elif operacion == "UNION":
        filas = []
        for t in t1 + t2:
            if t not in filas:
                filas.append(t)
    elif operacion == "INTERSECT":
        filas = []
        for t in t1:
            if t in t2 and t not in filas:
                filas.append(t)
    elif operacion == "EXCEPT":
        filas = []
        for t in t1:
            if t not in t2 and t not in filas:
                filas.append(t)
    else:
        raise ErrorSQL(f"operación de conjuntos desconocida: {operacion}")
    return [dict(zip(nombres, t)) for t in filas]


def ordenar(relacion, claves, contexto=None):
    """ORDER BY. claves = [(expresion, descendente, nulos_primero)]"""
    ctx = contexto if contexto is not None else relacion

    def comparar(a, b):
        for expr, desc, nulos_primero in claves:
            va, vb = expr(a, ctx), expr(b, ctx)
            if nulos_primero is None:
                nulos_primero = desc      # PostgreSQL: NULL es el valor "más grande"
            if va is None and vb is None:
                continue
            if va is None:
                return -1 if nulos_primero else 1
            if vb is None:
                return 1 if nulos_primero else -1
            if igual(va, vb):
                continue
            r = -1 if menor(va, vb) else 1
            return -r if desc else r
        return 0

    return sorted(relacion, key=functools.cmp_to_key(comparar))


def limitar(relacion, cantidad=None, desplazamiento=0):
    desplazamiento = desplazamiento or 0
    fin = None if cantidad is None else desplazamiento + cantidad
    return relacion[desplazamiento:fin]


def mostrar(relacion, titulo=None):
    """Imprime una relación como tabla de texto."""
    filas = [visibles(f) for f in relacion]
    if titulo:
        print(titulo)
    if not filas:
        print("  (0 filas)\n")
        return
    columnas = list(filas[0].keys())

    def fmt(v):
        if v is None:
            return "NULL"
        if isinstance(v, bool):
            return "TRUE" if v else "FALSE"
        if isinstance(v, float) and v.is_integer():
            return f"{v:.1f}"
        return str(v)

    anchos = [max(len(c), *(len(fmt(f.get(c))) for f in filas)) for c in columnas]
    linea = "+" + "+".join("-" * (a + 2) for a in anchos) + "+"
    print(linea)
    print("| " + " | ".join(c.ljust(a) for c, a in zip(columnas, anchos)) + " |")
    print(linea)
    for f in filas:
        print("| " + " | ".join(fmt(f.get(c)).ljust(a) for c, a in zip(columnas, anchos)) + " |")
    print(linea)
    print(f"  ({len(filas)} fila{'s' if len(filas) != 1 else ''})\n")


# ======================================================================
#  DDL
# ======================================================================

def _tabla(nombre):
    t = BD["tablas"].get(_n(nombre))
    if t is None:
        raise ErrorSQL(f"la tabla '{nombre}' no existe")
    return t


def crear_tabla(nombre, columnas, restricciones=()):
    llave = _n(nombre)
    if llave in BD["tablas"]:
        raise ErrorSQL(f"la tabla '{nombre}' ya existe")
    cols = []
    for c in columnas:
        c = dict(c)
        c["nombre"] = _n(c["nombre"])
        cols.append(c)
    nombres = [c["nombre"] for c in cols]
    if len(set(nombres)) != len(nombres):
        raise ErrorSQL(f"columnas duplicadas en la tabla '{nombre}'")
    for r in restricciones:
        if r["tipo"] in ("PRIMARY KEY", "UNIQUE"):
            for cn in r["columnas"]:
                if _n(cn) not in nombres:
                    raise ErrorSQL(f"la restricción usa la columna inexistente '{cn}'")
    BD["tablas"][llave] = {"nombre": nombre, "columnas": cols,
                           "restricciones": list(restricciones), "filas": [], "auto": {}}
    print(f"Tabla '{nombre}' creada ({len(cols)} columnas).")


def crear_vista(nombre, funcion):
    BD["vistas"][_n(nombre)] = funcion
    print(f"Vista '{nombre}' creada.")


def crear_indice(nombre, tabla, columnas, unico=False):
    t = _tabla(tabla)
    for c in columnas:
        if _n(c) not in [x["nombre"] for x in t["columnas"]]:
            raise ErrorSQL(f"el índice usa la columna inexistente '{c}'")
    BD["indices"][_n(nombre)] = {"tabla": _n(tabla), "columnas": [_n(c) for c in columnas], "unico": unico}
    if unico:
        t["restricciones"].append({"tipo": "UNIQUE", "columnas": columnas})
    print(f"Índice '{nombre}' creado sobre {tabla}({', '.join(columnas)}).")


def crear_objeto(tipo, nombre):
    BD["objetos"][(tipo.upper(), _n(nombre))] = {}
    print(f"{tipo.upper()} '{nombre}' creado.")


def crear_procedimiento(nombre, funcion, tipo="PROCEDURE"):
    BD["procedimientos"][_n(nombre)] = {"tipo": tipo, "funcion": funcion}
    print(f"{tipo} '{nombre}' creado.")


def ejecutar_procedimiento(nombre, *args):
    proc = BD["procedimientos"].get(_n(nombre))
    if proc is None:
        raise ErrorSQL(f"el procedimiento '{nombre}' no existe")
    return proc["funcion"](*args)


def crear_trigger(nombre, tabla, funcion):
    _tabla(tabla)
    BD["triggers"][_n(nombre)] = {"tabla": _n(tabla), "funcion": funcion}
    print(f"Trigger '{nombre}' creado sobre '{tabla}'.")


def _disparar_triggers(tabla):
    for tr in list(BD["triggers"].values()):
        if tr["tabla"] == _n(tabla):
            tr["funcion"]()


class alcance_local:
    """Contexto 'with' de una FUNCTION/PROCEDURE/TRIGGER: sus parámetros y DECLARE
    son locales y desaparecen al terminar la rutina."""
    def __init__(self, nombres, valores):
        self.alcance = {_n(n): v for n, v in zip(nombres, valores)}
        self.exterior = []

    def __enter__(self):
        LOCALES.append(self.alcance)
        # Dentro de la rutina no se ven las filas de la consulta que la llamó
        self.exterior = EXTERIOR[:]
        EXTERIOR.clear()

    def __exit__(self, *_):
        LOCALES.pop()
        EXTERIOR[:] = self.exterior


def alterar_agregar_columna(tabla, columna):
    t = _tabla(tabla)
    columna = dict(columna)
    columna["nombre"] = _n(columna["nombre"])
    if columna["nombre"] in [c["nombre"] for c in t["columnas"]]:
        raise ErrorSQL(f"la columna '{columna['nombre']}' ya existe en '{tabla}'")
    t["columnas"].append(columna)
    for f in t["filas"]:
        f[columna["nombre"]] = columna["default"]({}) if columna.get("default") else None
    print(f"Columna '{columna['nombre']}' agregada a '{tabla}'.")


def alterar_eliminar_columna(tabla, nombre):
    t = _tabla(tabla)
    nombre = _n(nombre)
    if nombre not in [c["nombre"] for c in t["columnas"]]:
        raise ErrorSQL(f"la columna '{nombre}' no existe en '{tabla}'")
    t["columnas"] = [c for c in t["columnas"] if c["nombre"] != nombre]
    for f in t["filas"]:
        f.pop(nombre, None)
    print(f"Columna '{nombre}' eliminada de '{tabla}'.")


def alterar_renombrar_columna(tabla, viejo, nuevo):
    t = _tabla(tabla)
    viejo, nuevo = _n(viejo), _n(nuevo)
    col_def = next((c for c in t["columnas"] if c["nombre"] == viejo), None)
    if col_def is None:
        raise ErrorSQL(f"la columna '{viejo}' no existe en '{tabla}'")
    col_def["nombre"] = nuevo
    for f in t["filas"]:
        f[nuevo] = f.pop(viejo)
    print(f"Columna '{viejo}' renombrada a '{nuevo}'.")


def alterar_tipo_columna(tabla, nombre, tipo):
    t = _tabla(tabla)
    col_def = next((c for c in t["columnas"] if c["nombre"] == _n(nombre)), None)
    if col_def is None:
        raise ErrorSQL(f"la columna '{nombre}' no existe en '{tabla}'")
    col_def["tipo"] = tipo
    for f in t["filas"]:
        f[col_def["nombre"]] = _convertir(f[col_def["nombre"]], col_def)
    print(f"Columna '{nombre}' cambiada a {tipo}.")


def alterar_agregar_restriccion(tabla, restriccion):
    _tabla(tabla)["restricciones"].append(restriccion)
    print(f"Restricción {restriccion['tipo']} agregada a '{tabla}'.")


def alterar_eliminar_restriccion(tabla, nombre):
    t = _tabla(tabla)
    t["restricciones"] = [r for r in t["restricciones"] if _n(r.get("nombre") or "") != _n(nombre)]
    print(f"Restricción '{nombre}' eliminada de '{tabla}'.")


def eliminar_objeto(tipo, nombre, modo=None):
    tipo, llave = tipo.upper(), _n(nombre)
    coleccion = {"TABLE": "tablas", "VIEW": "vistas", "INDEX": "indices",
                 "PROCEDURE": "procedimientos", "FUNCTION": "procedimientos",
                 "TRIGGER": "triggers"}.get(tipo)
    if coleccion:
        if llave not in BD[coleccion]:
            raise ErrorSQL(f"{tipo} '{nombre}' no existe")
        if tipo == "TABLE":
            dependientes = [n for n, t in BD["tablas"].items() if n != llave and any(
                c.get("referencia") and _n(c["referencia"][0]) == llave for c in t["columnas"])]
            if dependientes and modo != "CASCADE":
                raise ErrorSQL(f"no se puede eliminar '{nombre}': la referencian {dependientes}")
            for n in [n for n, i in BD["indices"].items() if i["tabla"] == llave]:
                del BD["indices"][n]
        del BD[coleccion][llave]
    else:
        if (tipo, llave) not in BD["objetos"]:
            raise ErrorSQL(f"{tipo} '{nombre}' no existe")
        del BD["objetos"][(tipo, llave)]
    print(f"{tipo} '{nombre}' eliminado.")


def truncar(tabla):
    t = _tabla(tabla)
    n = len(t["filas"])
    t["filas"].clear()
    t["auto"].clear()
    print(f"Tabla '{tabla}' vaciada ({n} filas eliminadas).")


def renombrar_tabla(viejo, nuevo):
    t = _tabla(viejo)
    if _n(nuevo) in BD["tablas"]:
        raise ErrorSQL(f"la tabla '{nuevo}' ya existe")
    del BD["tablas"][_n(viejo)]
    t["nombre"] = nuevo
    BD["tablas"][_n(nuevo)] = t
    print(f"Tabla '{viejo}' renombrada a '{nuevo}'.")


# ======================================================================
#  DML
# ======================================================================

_TIPOS_ENTEROS = ("INT", "INTEGER", "BIGINT", "SMALLINT")
_TIPOS_REALES = ("FLOAT", "DOUBLE", "NUMERIC", "DECIMAL", "MONEY")
_TIPOS_TEXTO = ("CHAR", "VARCHAR", "NVARCHAR", "TEXT")


def _convertir(valor, columna):
    """Verifica y convierte el valor al tipo de dato declarado de la columna."""
    if valor is None:
        return None
    tipo = columna["tipo"].upper()
    base = tipo.split("(")[0]
    args = re.findall(r"\d+", tipo)
    try:
        if base in _TIPOS_ENTEROS:
            if isinstance(valor, float) and not valor.is_integer():
                return round(valor)
            return int(_num(valor))
        if base in _TIPOS_REALES:
            v = float(_num(valor))
            if len(args) >= 2:
                v = round(v, int(args[1]))
            return v
        if base == "BOOLEAN":
            if isinstance(valor, str):
                return valor.strip().upper() in ("TRUE", "T", "1", "SI", "YES")
            return bool(valor)
        if base in _TIPOS_TEXTO:
            v = _texto(valor)
            if args and len(v) > int(args[0]):
                raise ErrorSQL(f"el valor '{v}' excede la longitud {args[0]} de la columna '{columna['nombre']}'")
            return v
    except (ValueError, TypeError):
        raise ErrorSQL(f"el valor {valor!r} no es válido para la columna '{columna['nombre']}' de tipo {tipo}")
    return valor


def _validar(t, fila, ignorar=None):
    """Restricciones: NOT NULL, PRIMARY KEY, UNIQUE, CHECK y REFERENCES."""
    nombre = t["nombre"]
    otras = [f for f in t["filas"] if f is not ignorar]
    grupos_unicos = []
    for c in t["columnas"]:
        v = fila.get(c["nombre"])
        if v is None and (c.get("no_nulo") or c.get("pk")):
            raise ErrorSQL(f"la columna '{c['nombre']}' de '{nombre}' no admite NULL")
        if c.get("pk") or c.get("unico"):
            grupos_unicos.append(([c["nombre"]], "PRIMARY KEY" if c.get("pk") else "UNIQUE"))
        if c.get("check") and c["check"](fila, None) is False:
            raise ErrorSQL(f"se violó la restricción CHECK de la columna '{c['nombre']}'")
        if c.get("referencia") and v is not None:
            _validar_referencia(c["referencia"][0], c["referencia"][1], [v])
    for r in t["restricciones"]:
        cols = [_n(x) for x in r.get("columnas", [])]
        if r["tipo"] in ("PRIMARY KEY", "UNIQUE"):
            grupos_unicos.append((cols, r["tipo"]))
            if r["tipo"] == "PRIMARY KEY" and any(fila.get(x) is None for x in cols):
                raise ErrorSQL(f"la llave primaria de '{nombre}' no admite NULL")
        elif r["tipo"] == "CHECK" and r["expresion"](fila, None) is False:
            raise ErrorSQL(f"se violó una restricción CHECK de '{nombre}'")
        elif r["tipo"] == "FOREIGN KEY":
            vals = [fila.get(x) for x in cols]
            if all(v is not None for v in vals):
                _validar_referencia(r["tabla_ref"], r["columnas_ref"], vals)
    for cols, tipo in grupos_unicos:
        clave = tuple(fila.get(x) for x in cols)
        if None in clave:
            continue
        if any(tuple(f.get(x) for x in cols) == clave for f in otras):
            raise ErrorSQL(f"valor duplicado {clave if len(clave) > 1 else clave[0]!r} para {tipo} ({', '.join(cols)}) en '{nombre}'")


def _validar_referencia(tabla_ref, columnas_ref, valores):
    ref = BD["tablas"].get(_n(tabla_ref))
    if ref is None:
        raise ErrorSQL(f"la tabla referenciada '{tabla_ref}' no existe")
    if not columnas_ref:
        columnas_ref = [c["nombre"] for c in ref["columnas"] if c.get("pk")]
    if not isinstance(columnas_ref, (list, tuple)):
        columnas_ref = [columnas_ref]
    cols = [_n(c) for c in columnas_ref]
    if not any(all(igual(f.get(c), v) for c, v in zip(cols, valores)) for f in ref["filas"]):
        raise ErrorSQL(f"llave foránea: no existe {tuple(valores) if len(valores) > 1 else valores[0]!r} en {tabla_ref}({', '.join(cols)})")


def _vista_de(t, fila):
    return _calificar(fila, t["nombre"])


def insertar(tabla, columnas, valores):
    t = _tabla(tabla)
    nombres = [c["nombre"] for c in t["columnas"]]
    columnas = [_n(c) for c in columnas] if columnas else nombres
    if len(columnas) != len(valores):
        raise ErrorSQL(f"INSERT: {len(columnas)} columnas pero {len(valores)} valores")
    for c in columnas:
        if c not in nombres:
            raise ErrorSQL(f"la columna '{c}' no existe en '{tabla}'")
    dados = dict(zip(columnas, valores))
    fila = {}
    for c in t["columnas"]:
        n = c["nombre"]
        if n in dados:
            v = dados[n]
        elif c.get("auto"):
            v = t["auto"].get(n, max([f[n] for f in t["filas"] if f.get(n) is not None] or [0])) + 1
        elif c.get("default"):
            v = c["default"]({}, None)
        else:
            v = None
        fila[n] = _convertir(v, c)
        if c.get("auto") and fila[n] is not None:
            t["auto"][n] = max(t["auto"].get(n, 0), fila[n])
    _validar(t, fila)
    t["filas"].append(fila)
    print(f"INSERT en '{tabla}': 1 fila insertada.")
    _disparar_triggers(tabla)


def actualizar(tabla, asignaciones, condicion=None):
    t = _tabla(tabla)
    defs = {c["nombre"]: c for c in t["columnas"]}
    for col_nombre, _ in asignaciones:
        if _n(col_nombre) not in defs:
            raise ErrorSQL(f"la columna '{col_nombre}' no existe en '{tabla}'")
    relacion = [_vista_de(t, f) for f in t["filas"]]
    nuevas = []
    contador = 0
    for original, vista in zip(t["filas"], relacion):
        if condicion is None or condicion(vista, relacion) is True:
            nueva = dict(original)
            for col_nombre, expr in asignaciones:   # todas se evalúan con los valores viejos
                nueva[_n(col_nombre)] = _convertir(expr(vista, relacion), defs[_n(col_nombre)])
            nuevas.append((original, nueva))
            contador += 1
    for original, nueva in nuevas:
        _validar(t, nueva, ignorar=original)
    for original, nueva in nuevas:
        original.clear()
        original.update(nueva)
    print(f"UPDATE en '{tabla}': {contador} fila{'s' if contador != 1 else ''} actualizada{'s' if contador != 1 else ''}.")
    _disparar_triggers(tabla)


def eliminar(tabla, condicion=None):
    t = _tabla(tabla)
    relacion = [_vista_de(t, f) for f in t["filas"]]
    conservar = [f for f, v in zip(t["filas"], relacion)
                 if not (condicion is None or condicion(v, relacion) is True)]
    n = len(t["filas"]) - len(conservar)
    t["filas"][:] = conservar
    print(f"DELETE en '{tabla}': {n} fila{'s' if n != 1 else ''} eliminada{'s' if n != 1 else ''}.")
    _disparar_triggers(tabla)


def declarar(nombre, tipo, valor=None):
    destino = LOCALES[-1] if LOCALES else VARS
    destino[_n(nombre)] = _convertir(valor, {"nombre": nombre, "tipo": tipo})
    if not LOCALES:
        print(f"Variable '{nombre}' ({tipo}) declarada = {'NULL' if valor is None else valor}.")


# ======================================================================
#  DCL
# ======================================================================

def _permiso(usuario, tabla):
    return BD["permisos"].setdefault((_n(usuario), _n(tabla)), {"otorgados": set(), "denegados": set()})


def _expandir(privilegios):
    todos = {"SELECT", "INSERT", "UPDATE", "DELETE"}
    res = set()
    for p in privilegios:
        res |= todos if p.upper() == "ALL" else {p.upper()}
    return res


def otorgar(privilegios, tabla, usuarios):
    _tabla(tabla)
    for u in usuarios:
        p = _permiso(u, tabla)
        p["otorgados"] |= _expandir(privilegios)
        p["denegados"] -= _expandir(privilegios)
    print(f"GRANT {', '.join(privilegios)} ON {tabla} TO {', '.join(usuarios)}")


def revocar(privilegios, tabla, usuarios):
    _tabla(tabla)
    for u in usuarios:
        _permiso(u, tabla)["otorgados"] -= _expandir(privilegios)
    print(f"REVOKE {', '.join(privilegios)} ON {tabla} FROM {', '.join(usuarios)}")


def denegar(privilegios, tabla, usuarios):
    _tabla(tabla)
    for u in usuarios:
        p = _permiso(u, tabla)
        p["denegados"] |= _expandir(privilegios)
        p["otorgados"] -= _expandir(privilegios)
    print(f"DENY {', '.join(privilegios)} ON {tabla} TO {', '.join(usuarios)}")


# ======================================================================
#  TCL (transacciones con copias del estado)
# ======================================================================

def _foto():
    return copy.deepcopy({"BD": BD, "VARS": VARS})


def _restaurar(foto):
    BD.clear()
    BD.update(copy.deepcopy(foto["BD"]))
    VARS.clear()
    VARS.update(copy.deepcopy(foto["VARS"]))


def iniciar_transaccion(nombre=None):
    _TRANS.clear()
    _TRANS.append((nombre, _foto()))
    print("Transacción iniciada.")


def confirmar():
    if not _TRANS:
        print("COMMIT sin transacción activa (sin efecto).")
        return
    _TRANS.clear()
    print("Transacción confirmada (COMMIT).")


def punto_guardado(nombre):
    if not _TRANS:
        raise ErrorSQL("SAVEPOINT fuera de una transacción")
    _TRANS.append((_n(nombre), _foto()))
    print(f"Punto de guardado '{nombre}' creado.")


def revertir(punto=None):
    if not _TRANS:
        raise ErrorSQL("ROLLBACK sin transacción activa")
    if punto is None:
        _restaurar(_TRANS[0][1])
        _TRANS.clear()
        print("Transacción revertida (ROLLBACK).")
        return
    for i in range(len(_TRANS) - 1, 0, -1):
        if _TRANS[i][0] == _n(punto):
            _restaurar(_TRANS[i][1])
            del _TRANS[i + 1:]
            print(f"Revertido al punto de guardado '{punto}'.")
            return
    raise ErrorSQL(f"el punto de guardado '{punto}' no existe")


# ======================================================================
#  Ejecución del programa generado
# ======================================================================

def ejecutar(sentencias):
    """Corre cada sentencia traducida; un error de ejecución no detiene a las siguientes."""
    errores = 0
    for numero, linea, texto, funcion in sentencias:
        CTES.clear()
        print(f"[{numero}] {texto}")
        try:
            funcion()
        except ErrorSQL as e:
            errores += 1
            print(f"    [EJECUCION] Línea {linea}: {e}\n")
        except RecursionError:
            errores += 1
            print(f"    [EJECUCION] Línea {linea}: recursión infinita\n")
        except Exception as e:      # error inesperado del programa generado
            errores += 1
            print(f"    [EJECUCION] Línea {linea}: error interno ({type(e).__name__}: {e})\n")
    print("=" * 60)
    print(f"Ejecución terminada: {len(sentencias)} sentencias, {errores} con error.")
    return errores
