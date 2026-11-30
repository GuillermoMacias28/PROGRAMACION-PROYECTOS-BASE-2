# Transpilador SQL → Python: código intermedio

## Lugar en el compilador

El código intermedio lo genera `src/codegen.py` a partir del AST anotado por el análisis semántico (representación de alto nivel, HIR). El resultado es una secuencia lineal de código de tres direcciones (representación de bajo nivel, LIR) en **cuartetos**. `src/codegen_python.py` traduce cada cuarteto a Python.

```
python src/main.py tests/valid/01_empresa_completa.sql              (cuartetos en pantalla)
python src/main.py tests/valid/01_empresa_completa.sql --tercetos   (también tercetos)
```

Los cuartetos y los tercetos se guardan en `salida/<nombre>_intermedio.txt`.

## Nombres en el código intermedio

| Nombre | Significado |
|---|---|
| `T1, T2, …` | temporales de las expresiones (código de tres direcciones) |
| `L1, L2, …` | etiquetas de salto |
| `E1, E2, …` | bloques de expresión: se evalúan por fila (`def E1(f, ctx)`) |
| `R1, R2, …` | relaciones temporales (resultado de cada operador relacional) |
| `S1, S2, …` | subconsultas dentro de expresiones (reciben la fila exterior) |
| `V#`, `P#` | cuerpos de vistas y de procedimientos/funciones/triggers |

## Instrucciones

### Expresiones (dentro de `DEF_EXPR … FIN_EXPR`)

| Cuádruplo | Significado | Python generado |
|---|---|---|
| `(CONST, v, -, T)` | constante | `T = v` |
| `(COL, tabla, col, T)` | lee una columna | `T = rt.col(f, 'tabla', 'col')` |
| `(op, a, b, T)` con op ∈ `+ - * / % \|\| == != > < >= <= AND OR LIKE ILIKE` | operación binaria | `T = rt.suma(a, b)` … |
| `(=, a, -, T)` | asignación | `T = a` |
| `(NOT \| NEG \| IS_NULL \| IS_NOT_NULL, a, -, T)` | operación unaria | `T = rt.no(a)` … |
| `(IN_LISTA, a, [T…], T)` | `a IN (v1, v2)` | `rt.en_lista(a, [...])` |
| `(IN_SUB \| EXISTS \| ESCALAR, …, S#, T)` | subconsulta | `rt.en_relacion(a, S1(f))` … |
| `(SALTAR_SI_FALSO, T, -, L)` | salto condicional | se reconstruye como `if T is True:` |
| `(SALTAR, -, -, L)` | salto incondicional | `else:` |
| `(ETIQUETA, -, -, L)` | destino de un salto | fin del `if/else` |
| `(PARAM, T, -, -)` + `(CALL, f, n, T)` | `param x` / `call p, n` de las notas | `T = rt.llamar('UPPER', [..])` |
| `(AGR_SUM, E#, DISTINCT?, T)` | agregado sobre el grupo | `rt.agregar('SUM', [E#(x) for x in grupo])` |
| `(VENTANA_AVG, E#, {particion, orden}, T)` | función con `OVER` | `rt.ventana(...)` |
| `(RETURN, T, -, -)` | `return y` de las notas | `return T` |

`BETWEEN` no tiene instrucción propia: `a BETWEEN b AND c` se traduce como `a >= b AND a <= c`.

En el código intermedio `=` es **asignación**, como en las notas; la igualdad de SQL (`=`) se escribe `==` y `<>` se escribe `!=`.

### Control de flujo: CASE

```sql
CASE WHEN salario > 100000 THEN 'Alto' ELSE 'Normal' END
```

Cuartetos (Tr es el temporal que guarda el resultado del CASE):
```
1. (COL, -, salario, T1)
2. (CONST, 100000, -, T2)
3. (>, T1, T2, T3)
4. (SALTAR_SI_FALSO, T3, -, L2)
5. (CONST, 'Alto', -, T4)
6. (=, T4, -, Tr)
7. (SALTAR, -, -, L1)
8. (ETIQUETA, -, -, L2)
9. (CONST, 'Normal', -, T5)
10. (=, T5, -, Tr)
11. (ETIQUETA, -, -, L1)
12. (RETURN, Tr, -, -)
```

Tercetos (igual que el ejemplo `if X > Y then Z = X else Z = Y + 1` de las notas):
```
1. (>, salario, 100000)
2. (saltar si falso, (1), (5))
3. (=, Tr, 'Alto')
4. (saltar, , (6))
5. (=, Tr, 'Normal')
6. (ret, Tr)
```

Python no tiene `goto`, así que el generador de Python reconoce este patrón de saltos y lo escribe como `if T3 is True: ... else: ...`.

### Consultas (álgebra relacional)

| Cuádruplo | Operador relacional |
|---|---|
| `(SCAN, tabla, alias, R)` | lectura de tabla, vista o CTE |
| `(JOIN_INNER\|LEFT\|RIGHT\|FULL\|CROSS, [R1, R2], E, R)` | reunión (⋈) |
| `(FILTRAR, R1, E, R2)` | selección σ (WHERE / HAVING) |
| `(AGRUPAR, R1, [E…], R2)` | agrupación γ (GROUP BY) |
| `(PROYECTAR, R1, [E AS nombre…], R2)` | proyección π (lista del SELECT) |
| `(DISTINTO, R1, -, R2)` | eliminación de duplicados |
| `(UNION\|UNION_ALL\|INTERSECT\|EXCEPT, R1, R2, R3)` | operaciones de conjuntos |
| `(ORDENAR, R1, [E ASC/DESC…], R2)` | ORDER BY |
| `(LIMITAR, R1, [n, desplazamiento], R2)` | LIMIT / OFFSET / TOP / FETCH |
| `(DEF_CTE, R, -, nombre)` | `WITH nombre AS (...)` |
| `(MOSTRAR, R, -, -)` | imprime el resultado |

Orden de evaluación de una consulta: `FROM → WHERE → GROUP BY → HAVING → SELECT → DISTINCT → ORDER BY → LIMIT`.

### Sentencias

| Grupo | Cuádruplos |
|---|---|
| DML | `INSERTAR`, `ACTUALIZAR`, `ELIMINAR`, `DECLARAR` |
| DDL | `CREAR_TABLA`, `CREAR_VISTA`, `CREAR_INDICE`, `CREAR_OBJETO`, `CREAR_RUTINA`, `CREAR_TRIGGER`, `ALT_*`, `ELIMINAR_OBJETO`, `TRUNCAR`, `RENOMBRAR_TABLA` |
| DCL | `OTORGAR`, `REVOCAR`, `DENEGAR` |
| TCL | `INICIAR_TRANS`, `CONFIRMAR`, `REVERTIR`, `PUNTO_GUARDADO` |

## Ejemplo

```sql
SELECT nombre FROM empleados WHERE salario > 50000;
```

```
SENTENCIA 1
  SCAN        empleados  empleados   R1
  DEF_EXPR    -          -           E1
    COL       -          salario     T1
    CONST     50000      -           T2
    >         T1         T2          T3
    RETURN    T3
  FIN_EXPR                           E1
  FILTRAR     R1         E1          R2
  DEF_EXPR                           E2
    COL       -          nombre      T4
    RETURN    T4
  FIN_EXPR                           E2
  PROYECTAR   R2         [E2 AS nombre]  R3
  MOSTRAR     R3
FIN_SENTENCIA 1
```

```python
def sentencia_1():
    R1 = rt.escanear('empleados', 'empleados')
    def E1(f, ctx=None):
        T1 = rt.col(f, None, 'salario')
        T2 = 50000
        T3 = rt.mayor(T1, T2)
        return T3
    R2 = rt.filtrar(R1, E1)
    def E2(f, ctx=None):
        T4 = rt.col(f, None, 'nombre')
        return T4
    R3 = rt.proyectar(R2, [('nombre', E2)])
    rt.mostrar(R3)
```

## Limitaciones conocidas

Ver `design_decisions.md`, sección 10.
