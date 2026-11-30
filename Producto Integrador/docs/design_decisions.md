# Decisiones de diseño

## 1. ANTLR para el léxico y el sintáctico

El lexer del semestre anterior ya estaba escrito como gramática de ANTLR (`grammar/SQL.g4`), así que el parser se generó con la misma herramienta. Los dos se generaron con ANTLR 4.13.1 y son de tipo LL(*). La gramática describe SQL completo (DDL, DML, DCL, TCL, CTE, subconsultas, funciones de ventana); escribir a mano un descendente recursivo de ese tamaño habría duplicado la gramática sin beneficio.

El código generado vive en `src/generated/` y no se edita a mano. Todo lo propio del proyecto (mensajes de error, recuperación, AST, semántico, generación) está en módulos separados para que la gramática pueda regenerarse sin perder trabajo.

## 2. Mensajes de error en español y recuperación

`parser.py` reemplaza la estrategia de errores de ANTLR por una subclase (`EstrategiaErrores`) que conserva el mismo algoritmo de recuperación, pero redacta los mensajes en español con línea y columna:

- **Inserción o eliminación de un token:** "falta ')' antes de ';'", "'FROM' está de más".
- **Sincronización con el conjunto FOLLOW:** después de un error el parser continúa con las siguientes sentencias.

Así se reportan todos los errores del archivo, no solo el primero.

## 3. `;` obligatorio sin cambiar la gramática

En `SQL.g4` el punto y coma es opcional (`sentencia : (...) PUNTO_COMA?`), porque así se definió para el analizador léxico. La especificación pide detectar la falta de punto y coma, así que `parser.py` revisa el árbol al terminar y reporta "falta ';' al final de la sentencia" cuando una sentencia no lo tiene. También revisa las sentencias que van dentro de `BEGIN … END`.

## 4. AST separado del árbol de ANTLR

El árbol de ANTLR conserva todos los tokens (paréntesis, comas, `AS`, `BY`…). `ast_builder.py` lo convierte en un AST de `dataclasses` (`ast_nodes.py`) que solo guarda lo significativo y la línea y columna de cada nodo. Durante la construcción:

- `!=` se normaliza a `<>`;
- `TRUE` y `FALSE`, que la gramática reconoce como identificadores, se convierten en literales booleanos;
- se calcula el nombre de cada columna de salida del `SELECT`.

El semántico y el generador trabajan sobre este AST, no sobre el árbol de ANTLR.

## 5. Ambigüedad de BETWEEN en la gramática

En la alternativa `expresion BETWEEN expresion AND_KW expresion`, el límite inferior puede ser cualquier expresión. En `x BETWEEN 1 AND 5 AND y = 2`, ANTLR puede tomar `1 AND 5` como un AND lógico. El constructor del AST compara el árbol con los tokens. Si los límites no coinciden, encierra `x BETWEEN a AND b` entre paréntesis y vuelve a analizar la expresión: entre paréntesis solo existe una interpretación válida. La solución definitiva sería restringir el límite inferior en la gramática.

## 6. Análisis semántico

- **Varios espacios de nombres.** Las tablas y vistas (catálogo), las rutinas y las variables se guardan por separado, como en SQL.
- **Alcances.** Las variables viven en una pila de alcances: el global y uno por cada `FUNCTION`, `PROCEDURE` o `TRIGGER`. Un parámetro o `DECLARE` dentro de una función no es visible fuera de ella, y puede llamarse igual que una variable global sin pisarla.
- **Marcos de consulta.** Cada `SELECT` tiene un marco con las relaciones de su `FROM`. Las subconsultas apilan su propio marco y pueden ver los de afuera (subconsultas correlacionadas). Las columnas sin calificar que existen en dos tablas se reportan como ambiguas.
- **Sistema de tipos por categorías.** Las categorías son ENTERO, DECIMAL, TEXTO, FECHA, BOOLEANO y NULL. La aritmética exige números (`VARCHAR + INT` es error). Las comparaciones exigen categorías compatibles (los números entre sí; el texto con las fechas). `WHERE`, `ON`, `HAVING`, `AND`, `OR` y `NOT` exigen booleanos.
- **Funciones.** Se valida el número y el tipo de los argumentos, tanto de las funciones predefinidas como de las definidas con `CREATE FUNCTION`. Una función regresa su último `SELECT`, que debe tener una columna del tipo declarado. Se reporta la asignación a una función (`UPDATE t SET f = …`, `INSERT INTO f …`).
- **Reglas de SQL.** Agregados prohibidos en `WHERE`, `GROUP BY` y `VALUES`. Columnas del `SELECT` que no están en `GROUP BY` ni dentro de un agregado. `UNION` con distinto número de columnas. `NOT NULL` sin valor y longitud de `VARCHAR(n)`.
- **Catálogo y transacciones.** El catálogo es estático pero respeta las transacciones: se respalda en `BEGIN` y `SAVEPOINT` y se restaura en `ROLLBACK`. Una tabla borrada dentro de una transacción revertida sigue existiendo para el análisis.
- **Errores en cascada.** Una expresión con error recibe el tipo "desconocido" para no provocar errores en cascada. Una declaración duplicada no reemplaza a la original.

## 7. Código intermedio según las notas de clase

El profesor indicó que el proyecto termina en la generación de código intermedio y que no se usa optimización. Por eso `codegen.py` sigue la notación de las notas de clase:

- **Cuartetos** `(operador, operando1, operando2, resultado)` con temporales `T1, T2, …`.
- **`=` es asignación;** la igualdad de SQL se escribe `==` y la desigualdad `!=`.
- **Control de flujo con saltos y etiquetas explícitas:** `SALTAR_SI_FALSO`, `SALTAR` y `ETIQUETA`.
- **Llamadas a funciones** con `PARAM x`, `CALL p, n` y `RETURN y`.
- **Vista en tercetos:** se genera a partir de los cuartetos, con referencias `(n)` y saltos a número de instrucción.

SQL es declarativo, así que las consultas se representan con operadores de álgebra relacional sobre relaciones temporales `R1, R2, …`: `SCAN`, `FILTRAR` (σ), `AGRUPAR` (γ), `PROYECTAR` (π), los `JOIN_*`, `ORDENAR` y `LIMITAR`. Las expresiones que se evalúan por fila forman bloques `E1, E2, …` de código de tres direcciones.

## 8. Python como código objeto, con una biblioteca de soporte

Cada cuarteto se traduce a una línea de Python. Las operaciones se delegan a `sql_runtime.py` (`rt.suma`, `rt.mayor`, `rt.filtrar`, …) para respetar la semántica de SQL:

- **Lógica de tres valores con NULL:** `1 + NULL = NULL`, y `WHERE` solo conserva las filas con condición `TRUE`.
- **División entera** entre enteros.
- **Restricciones** `PRIMARY KEY`, `FOREIGN KEY`, `CHECK`, `UNIQUE` y `NOT NULL`.
- **Transacciones** con respaldos del estado.

Python no tiene `goto`, así que el generador reconoce el patrón de saltos del `CASE` y lo escribe como `if/else`. Las rutinas generadas usan `with rt.alcance_local(...)`, de modo que los parámetros y los `DECLARE` locales desaparecen al terminar la función.

## 9. Errores en cada fase

`errors.py` define un solo formato, `[FASE] Línea L, Columna C: mensaje`, para las fases LEXICO, PARSER, SEMANTICO y EJECUCION. El pipeline aborta después de la fase que tuvo errores, con un código de salida distinto para cada fase (1, 2 o 3). En ejecución, un error en una sentencia se reporta con su línea y las demás sentencias siguen ejecutándose.

## 10. Limitaciones conocidas

- Los datos viven en memoria: el programa generado empieza con la base vacía.
- La gramática no tiene `EXEC`/`CALL`, `IF` ni `WHILE`. Los procedimientos se crean pero no se pueden invocar desde SQL, y el control de flujo se expresa con `CASE` (anidable).
- `CAST(x AS tipo)` no está en la gramática.
- El análisis de restricciones (llave duplicada, llave foránea inexistente) depende de los datos, así que se hace en ejecución.
