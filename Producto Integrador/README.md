# SQLexer — Transpilador de SQL a Python

Compilador educativo que traduce programas escritos en **SQL** a **Python**. Incluye análisis léxico, análisis sintáctico (con ANTLR 4), construcción de un AST, análisis semántico con tabla de símbolos, generación de código intermedio (cuartetos y tercetos) y traducción a un programa Python que se ejecuta sobre una base de datos en memoria.

## Información del curso

- **Materia:** Programación de Sistemas de Base 2
- **Institución:** Universidad Autónoma de Tamaulipas, Facultad de Ingeniería Tampico
- **Semestre:** Otoño 2026
- **Profesor:** Dante Adolfo Muñoz Quintero

## Integrantes

| Nombre | Matrícula |
|---|---|
| Jiménez Blanco José Antonio | 2181270004|
| Macías Tijerina Guillermo Antonio | 2203339010 |
| Pecero Acevedo Héctor Humberto | 2203330156 |
| Ponce Medina Ángel | 2203330157 |

## Descripción del lenguaje

El lenguaje fuente es SQL (archivos `.sql` o `.txt`): DDL (`CREATE`, `ALTER`, `DROP`, `TRUNCATE`, `RENAME`), DML (`SELECT`, `INSERT`, `UPDATE`, `DELETE`), DCL (`GRANT`, `REVOKE`, `DENY`), TCL (`BEGIN`, `COMMIT`, `ROLLBACK`, `SAVEPOINT`), variables (`DECLARE`), funciones (`CREATE FUNCTION`), procedimientos y triggers.

**Ejemplo:**

```sql
DECLARE bono_base INT = 500;

CREATE FUNCTION factorial(n INT) INT BEGIN
    SELECT CASE WHEN n <= 1 THEN 1 ELSE n * factorial(n - 1) END;
END;

CREATE TABLE empleados (id INT PRIMARY KEY, nombre VARCHAR(40) NOT NULL, salario DECIMAL(10,2));
INSERT INTO empleados VALUES (1, 'Ana', 45000), (2, 'Luis', 120000);

SELECT nombre, salario * 1.1 AS nuevo_salario, factorial(5) AS f5
FROM empleados WHERE salario > 40000 ORDER BY salario DESC;
```

## Fases del compilador

1. **Léxico** — Tokenización con el lexer de ANTLR y el diccionario de tokens ✅
2. **Sintáctico** — Parser de ANTLR, errores con línea y columna, recuperación y construcción del AST ✅
3. **Semántico** — Tabla de símbolos con alcances; validación de tipos, declaraciones y funciones ✅
4. **Generación de código intermedio** — Cuartetos (código de tres direcciones) y tercetos, traducidos a Python ✅

## Cómo ejecutar

### Requisitos

- Python 3.11 o más reciente
- `antlr4-python3-runtime` 4.13.1
- Java y ANTLR 4.13.1, solo si se modifica la gramática y se regenera el parser

### Compilar y ejecutar

```bash
# Clonar el repositorio (el proyecto está en la carpeta "producto integrador")
git clone https://github.com/GuillermoMacias28/PROGRAMACION-PROYECTOS-BASE-2.git
cd "PROGRAMACION-PROYECTOS-BASE-2/producto integrador"
pip install -r requirements.txt

# Traducir y ejecutar un programa
python src/main.py tests/valid/01_empresa_completa.sql

# Ver también los tokens, el AST anotado y los tercetos
python src/main.py examples/entrada/hola_mundo.sql --tokens --ast --tercetos

# Ejecutar la suite de pruebas
python tests/test_runner.py
```

Cada ejecución guarda en `salida/` (o en la carpeta que se indique con `-o`):

| Archivo | Contenido |
|---|---|
| `<nombre>_intermedio.txt` | código intermedio: cuartetos y tercetos |
| `<nombre>_generado.py` | programa Python equivalente (se puede correr solo) |
| `<nombre>_salida.txt` | todo lo que imprimió el traductor, incluida la ejecución |

### Regenerar el lexer y el parser (solo si cambia la gramática)

```bash
cd grammar
antlr4 -Dlanguage=Python3 -visitor -o ../src/generated SQL.g4
```

## Estructura del proyecto

Repositorio: https://github.com/GuillermoMacias28/PROGRAMACION-PROYECTOS-BASE-2 (carpeta `producto integrador/`)

```
producto integrador/
├── src/                     # Código fuente del compilador
│   ├── main.py              # Punto de entrada: integra todas las fases
│   ├── tokens.py            # Diccionario de tokens y estructura Token
│   ├── lexer.py             # Fase 1: análisis léxico
│   ├── parser.py            # Fase 2: análisis sintáctico (errores y recuperación)
│   ├── ast_nodes.py         # Nodos del AST
│   ├── ast_builder.py       # Árbol de ANTLR -> AST
│   ├── symbol_table.py      # Tabla de símbolos con alcances
│   ├── semantic_analyzer.py # Fase 3: análisis semántico
│   ├── codegen.py           # Fase 4: código intermedio (cuartetos / tercetos)
│   ├── codegen_python.py    # Traducción de los cuartetos a Python
│   ├── sql_runtime.py       # Soporte en ejecución para el Python generado
│   ├── errors.py            # Manejo unificado de errores
│   ├── utils.py             # Impresión del AST y de tablas
│   └── generated/           # Lexer y parser generados por ANTLR
├── grammar/SQL.g4           # Gramática formal (ANTLR 4)
├── tests/
│   ├── valid/               # 6 programas válidos
│   ├── invalid/             # 6 programas con errores (léxicos, sintácticos, semánticos, de tipo, ejecución)
│   ├── test_runner.py       # Suite de pruebas
│   └── salida/              # Archivos generados por el traductor para cada prueba
├── docs/                    # PDF entregable, diagramas y decisiones de diseño
└── examples/
    ├── entrada/             # Programas de ejemplo
    └── salida/              # Archivos generados por el traductor para esos ejemplos
```

## Tokens reconocidos

- **Palabras reservadas:** `SELECT`, `FROM`, `WHERE`, `INSERT`, `UPDATE`, `DELETE`, `CREATE`, `ALTER`, `DROP`, `JOIN`, `GROUP BY`, `ORDER BY`, `CASE`, `WHEN`, `BEGIN`, `COMMIT`, `GRANT`, …
- **Tipos de dato:** `INT`, `BIGINT`, `DECIMAL`, `FLOAT`, `VARCHAR`, `CHAR`, `TEXT`, `BOOLEAN`, `DATE`, …
- **Funciones:** `COUNT`, `SUM`, `AVG`, `MAX`, `MIN`, `UPPER`, `LOWER`, `LENGTH`, `ROUND`, `COALESCE`, …
- **Operadores:** `+` `-` `*` `/` `%` `||` `=` `<>` `!=` `>` `<` `>=` `<=`
- **Delimitadores:** `;` `,` `.` `(` `)`
- **Literales:** números enteros y decimales, cadenas `'texto'`, identificadores

## Reportes de error

Todas las fases reportan errores con ubicación exacta. El compilador no se detiene en el primer error: muestra todos los errores de la fase antes de abortar.

```
[LEXICO]    Línea 7, Columna 47: símbolo no reconocido '@'
[PARSER]    Línea 9, Columna 49: falta ')' antes de ';'
[PARSER]    Línea 11, Columna 29: falta ';' al final de la sentencia antes de 'SELECT'
[SEMANTICO] Línea 13, Columna 8: la función 'multiplicar' espera 2 argumento(s) pero recibió 1
[SEMANTICO] Línea 13, Columna 14: no se puede aplicar '+' entre VARCHAR y INT
[EJECUCION] Línea 12: división entre cero
```

## Documentación completa

- [`docs/entregable_final.pdf`](docs/entregable_final.pdf) — especificación, arquitectura, implementación y demostración funcional
- [`docs/design_decisions.md`](docs/design_decisions.md) — decisiones de diseño
- [`docs/codigo_intermedio.md`](docs/codigo_intermedio.md) — juego de instrucciones del código intermedio
- [`docs/architecture.png`](docs/architecture.png) y [`docs/grammar_diagram.png`](docs/grammar_diagram.png)

## Resumen de cambios

| Aspecto | Semestre anterior | Este semestre |
|---|---|---|
| Alcance | Analizador léxico | Transpilador completo SQL → Python |
| Archivos clave | `SQL.g4`, `SQLLexer.py`, `main.py` | + `parser.py`, `ast_nodes.py`, `ast_builder.py`, `semantic_analyzer.py`, `symbol_table.py`, `codegen.py`, `codegen_python.py` |
| Pruebas | Archivos sueltos | 6 válidas y 6 inválidas con `test_runner.py` |
| Salida | Lista de tokens | Código intermedio, programa Python y su ejecución |
