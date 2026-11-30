"""
generar_pdf.py — Genera docs/entregable_final.pdf
==================================================

Corre el compilador sobre las pruebas para tomar salidas REALES y arma el
documento de demostración funcional (tamaño carta). La portada y el índice
no llevan número de página; la numeración empieza en la sección 1 y el
índice muestra el número de página de cada sección y subsección.

Requiere:  pip install weasyprint pypdf
Uso:       python docs/generar_pdf.py
"""

import html
import inspect
import io
import os
import re
import subprocess
import sys
import tempfile

import weasyprint
from pypdf import PdfReader, PdfWriter

DOCS = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(DOCS)
sys.path[:0] = [os.path.join(REPO, "src"), os.path.join(REPO, "src", "generated")]

REPO_URL = "github.com/GuillermoMacias28/PROGRAMACION-PROYECTOS-BASE-2"
CARPETA = "producto integrador"
TMP = tempfile.mkdtemp()

EQUIPO = [
    ("Jiménez Blanco José Antonio", "JJ", "#1f5fae"),
    ("Macías Tijerina Guillermo Antonio", "GM", "#0f7b6c"),
    ("Pecero Acevedo Héctor Humberto", "HP", "#d9730d"),
    ("Ponce Medina Ángel", "AP", "#7b2d9b"),
]
PROFESOR = "Dante Adolfo Muñoz Quintero"
PERIODO = "Otoño 2026"
FECHA = "Noviembre 2026"


def esc(t):
    return html.escape(t, quote=False)


def correr(ruta, *extra):
    r = subprocess.run([sys.executable, os.path.join(REPO, "src", "main.py"), ruta, "-o", TMP, *extra],
                       capture_output=True, text=True, encoding="utf-8",
                       env=dict(os.environ, PYTHONIOENCODING="utf-8"), cwd=REPO)
    return r.stdout


def leer(ruta):
    with open(os.path.join(REPO, ruta), encoding="utf-8") as f:
        return f.read()


def entre(texto, inicio, fin=None, incluir_fin=False):
    i = texto.index(inicio)
    if fin is None:
        return texto[i:]
    j = texto.index(fin, i + len(inicio))
    return texto[i:j + (len(fin) if incluir_fin else 0)]


def codigo(texto, pie=None, clase=""):
    texto = texto.strip("\n")
    pie_html = f"<figcaption>{pie}</figcaption>" if pie else ""
    return f'<figure class="codigo {clase}"><pre>{esc(texto)}</pre>{pie_html}</figure>'


def fuente(objeto, quitar_doc=False):
    s = inspect.getsource(objeto)
    s = inspect.cleandoc("\n" + s) if s.startswith(" ") else s
    if quitar_doc:
        s = re.sub(r'\n(\s*)"""[\s\S]*?"""\n', "\n", s, count=1)
    return s


def compactar(tabla, limites):
    """Re-dibuja una tabla de texto (+---+) con columnas más angostas para que quepa en la página."""
    lineas = tabla.strip("\n").splitlines()
    borde = next(l for l in lineas if l.startswith("+"))
    cortes = [i for i, c in enumerate(borde) if c == "+"]
    filas = []
    for l in lineas:
        if l.startswith("+"):
            filas.append(None)
        else:
            celdas = [l[a + 1:b] for a, b in zip(cortes, cortes[1:])]
            filas.append([c[1:].rstrip() if j == 1 else c.strip() for j, c in enumerate(celdas)])

    def corta(t, n):
        return t if len(t) <= n else t[:n - 1] + "…"
    datos = [f for f in filas if f]
    anchos = [min(lim, max(len(f[j]) for f in datos)) for j, lim in enumerate(limites)]
    linea = "+" + "+".join("-" * (a + 2) for a in anchos) + "+"
    salida = []
    for f in filas:
        if f is None:
            salida.append(linea)
        else:
            celdas = []
            for j, (t, a) in enumerate(zip(f, anchos)):
                celdas.append(corta(t, a).ljust(a))
            salida.append("| " + " | ".join(celdas) + " |")
    return "\n".join(salida)


def errores(salida):
    return "\n".join(l.strip() for l in salida.splitlines()
                     if re.search(r"\[(LEXICO|PARSER|SEMANTICO|EJECUCION)\]", l)
                     or "Compilación fallida" in l or "Ejecución terminada" in l)


import ast_builder
import codegen
import codegen_python
import errors
import parser as parser_sql
import semantic_analyzer
import symbol_table
from tokens import resumen_categorias

V1 = "tests/valid/01_empresa_completa.sql"
salida_v1 = correr(V1, "--breve")
intermedio_v1 = open(os.path.join(TMP, "01_empresa_completa_intermedio.txt"), encoding="utf-8").read()
python_v1 = open(os.path.join(TMP, "01_empresa_completa_generado.py"), encoding="utf-8").read()

mini = os.path.join(TMP, "mini.sql")
with open(mini, "w", encoding="utf-8") as f:
    f.write("CREATE TABLE empleados (nombre VARCHAR(40), salario DECIMAL(10,2));\n"
            "SELECT nombre, salario * 1.1 AS nuevo FROM empleados WHERE salario > 50000;\n")
salida_mini = correr(mini, "--tokens", "--ast", "--tercetos", "--no-ejecutar")
intermedio_mini = open(os.path.join(TMP, "mini_intermedio.txt"), encoding="utf-8").read()
python_mini = open(os.path.join(TMP, "mini_generado.py"), encoding="utf-8").read()

salidas_inv = {n: correr(f"tests/invalid/{n}.sql", "--breve") for n in
               ("01_errores_lexicos", "02_errores_sintacticos", "03_errores_semanticos", "04_errores_tipo",
                "05_variables_no_declaradas", "06_errores_ejecucion")}
salida_v5 = correr("tests/valid/05_funciones_alcance.sql", "--breve")
pruebas = subprocess.run([sys.executable, "tests/test_runner.py"], capture_output=True, text=True,
                         encoding="utf-8", cwd=REPO).stdout


def sentencia_ci(texto, n):
    """Filas de la tabla de cuartetos de la sentencia n."""
    lineas = texto.splitlines()
    inicio = next(i for i, l in enumerate(lineas) if re.match(rf"\| \d+\s+\| SENTENCIA {n}\s", l))
    fin = next(i for i, l in enumerate(lineas) if i > inicio and re.match(rf"\| \d+\s+\| FIN_SENTENCIA\s+\| {n}\s", l))
    encabezado = lineas[:3] if lineas[0].startswith("+") else None
    tabla = [l for l in texto.splitlines() if l.startswith("+") or l.startswith("| No.")][:3]
    return "\n".join(tabla + lineas[inicio:fin + 1] + [tabla[0]])


TOC = []


def h1(num, titulo, ident):
    TOC.append((1, ident, f"{num}&nbsp;&nbsp;{titulo}"))
    return f'<h1 id="{ident}"><span class="num">{num}</span>{titulo}</h1>'


def h2(num, titulo, ident):
    TOC.append((2, ident, f"{num} {titulo}"))
    return f'<h2 id="{ident}">{num} {titulo}</h2>'


def nota(texto, clase="info"):
    return f'<div class="nota {clase}">{texto}</div>'


cats = resumen_categorias()
filas_tokens = [
    ("PALABRA_RESERVADA", ", ".join(cats["PALABRA_RESERVADA"][:16]) + f", … ({len(cats['PALABRA_RESERVADA'])} en total)",
     "Palabras reservadas de DDL, DML, DCL, TCL y cláusulas"),
    ("TIPO_DATO", ", ".join(cats["TIPO_DATO"]), "Tipos de dato de columnas, variables y parámetros"),
    ("FUNCION", ", ".join(cats["FUNCION"]), "Funciones de agregado y escalares predefinidas"),
    ("IDENTIFICADOR", "empleados, salario, e, \"nombre largo\"", "Tablas, columnas, alias, variables y funciones"),
    ("NUMERO_ENTERO", "0, 42, 2203339010", "Literales enteros"),
    ("NUMERO_DECIMAL", "3.14, 0.16, 45000.50", "Literales de punto flotante"),
    ("CADENA", "'Ana', 'Ventas', 'O''Brien'", "Cadenas entre comillas simples"),
    ("OPERADOR", "  ".join(cats["OPERADOR"]) + "  !=", "Aritméticos, concatenación y relacionales"),
    ("DELIMITADOR", "  ".join(cats["DELIMITADOR"]), "Separadores y agrupación"),
]
tabla_tokens = "".join(f"<tr><td><b>{a}</b></td><td><code>{esc(b)}</code></td><td>{c}</td></tr>" for a, b, c in filas_tokens)

validaciones = [
    ("Tabla, columna, alias, variable o función no declarada", "Error"),
    ("Columna ambigua (existe en dos tablas del FROM)", "Error"),
    ("Redeclaración de variable en el mismo alcance; tabla, vista o rutina repetida", "Error"),
    ("Variable local usada fuera de su función", "Error"),
    ("Número o tipo de argumentos incorrecto en una llamada", "Error"),
    ("Asignación a una función (UPDATE … SET f = …, INSERT INTO f)", "Error"),
    ("El SELECT final de una FUNCTION no regresa el tipo declarado", "Error"),
    ("Operación aritmética con texto (VARCHAR + INT)", "Error"),
    ("Comparación entre tipos incompatibles", "Error"),
    ("Condición no booleana en WHERE, ON, HAVING, AND, OR, NOT, CHECK", "Error"),
    ("Valor de tipo incompatible, NULL en NOT NULL o texto más largo que VARCHAR(n)", "Error"),
    ("Agregado en WHERE / GROUP BY / VALUES; columna fuera de GROUP BY", "Error"),
    ("UNION / INTERSECT / EXCEPT con distinto número de columnas", "Error"),
    ("Punto de guardado inexistente en ROLLBACK TO", "Error"),
]
tabla_val = "".join(f"<tr><td>{a}</td><td class='err'>■ {b}</td></tr>" for a, b in validaciones)

fases = [
    ("Léxico", "Archivo fuente", "Lista de tokens", "lexer.py, tokens.py, SQLLexer.py"),
    ("Sintáctico", "Lista de tokens", "Árbol de ANTLR → AST", "parser.py, SQLParser.py, ast_builder.py, ast_nodes.py"),
    ("Semántico", "AST", "AST anotado + tabla de símbolos", "semantic_analyzer.py, symbol_table.py"),
    ("Código intermedio", "AST anotado", "Cuartetos / tercetos → programa Python",
     "codegen.py, codegen_python.py"),
    ("Ejecución", "Programa Python", "Resultados de las consultas", "sql_runtime.py"),
]
tabla_fases = "".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td><td><code>{d}</code></td></tr>"
                      for a, b, c, d in fases)

ejemplo_funcion = """CREATE FUNCTION impuesto(monto DECIMAL(10,2)) DECIMAL(10,2) BEGIN
    DECLARE extra DECIMAL(5,2) = 0.05;           -- variable local
    SELECT CASE WHEN monto > 100000 THEN monto * (tasa_isr + extra)
                ELSE monto * tasa_isr             -- tasa_isr es global
           END;
END;

SELECT nombre, impuesto(salario) AS isr FROM empleados;"""

ejemplo_consulta = """SELECT d.nombre AS departamento, COUNT(e.id) AS empleados,
       SUM(e.salario) AS nomina
FROM departamentos AS d
LEFT JOIN empleados AS e ON e.dept_id = d.id
WHERE d.presupuesto BETWEEN 100000 AND 600000
GROUP BY d.nombre
HAVING COUNT(e.id) > 0
ORDER BY nomina DESC
LIMIT 3;"""

ejemplo_tcl = """BEGIN TRANSACTION;
UPDATE cuentas SET saldo = saldo - 200 WHERE id = 1;
SAVEPOINT transferencia;
DELETE FROM cuentas WHERE id = 3;
ROLLBACK TO SAVEPOINT transferencia;
COMMIT;
GRANT SELECT, UPDATE ON cuentas TO cajero;"""

tokens_mini = "\n".join(entre(salida_mini, "  1: (", "Tokens generados").rstrip().splitlines()[:16]) + "\n  …"
ast_mini = entre(salida_mini, "AST anotado con tipos:", "Verificación de tipos").strip()
ast_mini = "\n".join(l for l in ast_mini.splitlines()[1:] if l.strip())
ast_mini = ast_mini[ast_mini.index("SentenciaSelect"):] if "SentenciaSelect" in ast_mini else ast_mini
ast_mini = "\n".join(l[8:] if l.startswith("        ") else l for l in ast_mini.splitlines())

LIM_CI = (4, 22, 22, 28, 10)
cuartetos_mini = compactar(sentencia_ci(intermedio_mini, 2), LIM_CI)
tercetos_mini = entre(intermedio_mini, "Sentencia 2:").strip()
python_mini_s2 = entre(python_mini, "def sentencia_2():", "\n\nSENTENCIAS").strip()

cuartetos_bono = compactar(sentencia_ci(intermedio_v1, 8), LIM_CI)
tercetos_bono = entre(intermedio_v1, "Sentencia 8:", "Sentencia 9:").strip()
python_bono = entre(python_v1, "def sentencia_8():", "\n\ndef sentencia_9").strip()

fases_v1 = entre(salida_v1, "  FASE 1", "  FASE 4")
fases_v1 = re.sub(r"=+\n", "", fases_v1).strip()
_ts = entre(fases_v1, "+---", "Verificación de tipos")
fases_v1 = fases_v1.replace(_ts, compactar(_ts, (14, 10, 13, 18, 5, 34)) + "\n")
ejec_v1 = entre(salida_v1, "[10] SELECT factorial", "[14] UPDATE").strip()
fin_v1 = entre(salida_v1, "[17] SELECT tasa_isr").strip()

pdf_partes = {}

CONTENIDO = f"""
{h1(1, "Introducción", "s1")}
<p>En el semestre anterior el equipo construyó el <b>analizador léxico</b> de SQL: la gramática <code>SQL.g4</code>,
el lexer generado con ANTLR 4 y un diccionario de tokens que clasificaba cada palabra del archivo fuente. Este semestre
se completaron las fases restantes para obtener un <b>transpilador de SQL a Python</b>: un programa que lee un archivo
con sentencias SQL, verifica que esté bien escrito y que tenga sentido, lo traduce a código intermedio y finalmente
a un programa Python que produce los mismos resultados.</p>
<ul class="bullets">
<li><b>Parser con ANTLR y AST propio.</b> El parser generado valida la estructura gramatical; sus mensajes de error
se redactaron en español con línea y columna, y se conserva la recuperación de ANTLR para reportar todos los errores.
Un constructor recorre el árbol de ANTLR y crea un Árbol de Sintaxis Abstracta (AST) con nodos <code>dataclass</code>.</li>
<li><b>Análisis semántico.</b> Una tabla de símbolos con alcances (global y local de cada función) permite validar
declaraciones, tipos, llamadas a funciones y reglas propias de SQL como <code>GROUP BY</code> y los agregados.</li>
<li><b>Generación de código intermedio.</b> El AST anotado se traduce a <b>cuartetos</b> (código de tres direcciones
con temporales <code>T#</code> y saltos con etiquetas) y se muestra también en <b>tercetos</b>, siguiendo la notación
vista en clase. Los cuartetos se traducen después a Python.</li>
<li><b>Manejo unificado de errores.</b> Todas las fases reportan sus errores con el formato
<code>[FASE] Línea L, Columna C: mensaje</code>.</li>
</ul>
{nota("<b>Resultado:</b> un traductor completo que analiza, valida, traduce y ejecuta programas SQL reales —con tablas, "
      "restricciones, consultas con JOIN y subconsultas, funciones recursivas, transacciones y permisos—, probado con "
      "6 programas válidos y 6 programas con errores intencionales en cada fase.")}

{h1(2, "Objetivos", "s2")}
{h2("", "Objetivo General", "s2-1")}
<p>Completar el transpilador SQL → Python implementando el análisis sintáctico con construcción de un AST, el análisis
semántico con tabla de símbolos y la generación de código intermedio, integrando todas las fases en un pipeline
unificado que pueda analizar, validar, traducir y ejecutar programas escritos en SQL.</p>
{h2("", "Objetivos Específicos", "s2-2")}
<ol class="objetivos">
<li>Implementar el analizador sintáctico con ANTLR 4 sobre la gramática <code>SQL.g4</code>, reportando errores con
línea, columna y descripción, y recuperándose para seguir analizando.</li>
<li>Construir un AST con nodos para expresiones, consultas y sentencias (DDL, DML, DCL, TCL).</li>
<li>Implementar una tabla de símbolos con alcances global y local para variables, parámetros, tablas, vistas y rutinas.</li>
<li>Validar tipos, declaraciones, llamadas a funciones y reglas semánticas de SQL en todas las construcciones.</li>
<li>Generar código intermedio en cuartetos (código de tres direcciones) y tercetos, y traducirlo a Python.</li>
<li>Detectar y reportar errores con ubicación precisa (línea y columna) en todas las fases, incluida la ejecución.</li>
<li>Probar el traductor con 5 o más programas válidos y 4 o más programas con errores intencionales.</li>
</ol>

{h1(3, "Especificación del Lenguaje", "s3")}
<p>El lenguaje fuente es SQL. La gramática formal está en <code>grammar/SQL.g4</code> (ANTLR 4) y abarca
consultas (<code>SELECT</code> con <code>WITH</code>, <code>JOIN</code>, <code>GROUP BY</code>, <code>HAVING</code>,
operaciones de conjuntos, subconsultas y funciones de ventana), manipulación de datos (<code>INSERT</code>,
<code>UPDATE</code>, <code>DELETE</code>), definición de objetos (<code>CREATE</code>, <code>ALTER</code>,
<code>DROP</code>, <code>TRUNCATE</code>, <code>RENAME</code>), variables (<code>DECLARE</code>), funciones,
procedimientos y triggers, permisos (<code>GRANT</code>, <code>REVOKE</code>, <code>DENY</code>) y transacciones
(<code>BEGIN</code>, <code>COMMIT</code>, <code>ROLLBACK</code>, <code>SAVEPOINT</code>). Los archivos de entrada son
de texto plano con extensión <code>.sql</code> o <code>.txt</code>.</p>
{h2("3.1", "Categorías de Token", "s3-1")}
<p>El diccionario de tokens (<code>src/tokens.py</code>) clasifica cada uno de los tipos de token del lexer de ANTLR.
Los espacios y comentarios (<code>-- …</code> y <code>/* … */</code>) se reconocen pero no llegan al parser.</p>
<table class="tabla"><thead><tr><th>Categoría</th><th>Ejemplos</th><th>Descripción</th></tr></thead>
<tbody>{tabla_tokens}</tbody></table>
<p>Ejemplo real de la salida de la fase léxica (<code>--tokens</code>) para
<code>SELECT nombre, salario * 1.1 AS nuevo FROM empleados WHERE salario &gt; 50000;</code>:</p>
{codigo(tokens_mini, "Tokens con su tipo, categoría, línea y columna")}
{h2("3.2", "Construcciones del Lenguaje", "s3-2")}
<p><b>Función con parámetros, variable local y variable global:</b></p>
{codigo(ejemplo_funcion, "Programa válido: declaración de función y uso dentro de una consulta")}
<p><b>Consulta con JOIN, filtros, agrupación y ordenamiento:</b></p>
{codigo(ejemplo_consulta, "Consulta: LEFT JOIN + WHERE con BETWEEN + GROUP BY + HAVING + ORDER BY + LIMIT")}
<p><b>Transacciones y permisos:</b></p>
{codigo(ejemplo_tcl, "TCL y DCL")}
<p>El diagrama de la gramática resume las producciones principales; <code>sentencia</code> es recursiva porque
el cuerpo de una función, procedimiento o trigger contiene a su vez sentencias.</p>
<figure class="imagen"><img src="file://{DOCS}/grammar_diagram.png" style="width:100%">
<figcaption>Árbol de producciones de <code>SQL.g4</code> (docs/grammar_diagram.png)</figcaption></figure>

{h1(4, "Arquitectura del Compilador", "s4")}
<p>El traductor está organizado como un pipeline de fases secuenciales. Cada fase recibe la representación que
produjo la anterior, la transforma y puede reportar errores al módulo unificado <code>errors.py</code>. Si una fase
encuentra errores, se muestran todos y la compilación se detiene antes de la siguiente fase.</p>
<figure class="imagen"><img src="file://{DOCS}/architecture.png" style="width:80%">
<figcaption>Arquitectura del transpilador (docs/architecture.png)</figcaption></figure>
<table class="tabla"><thead><tr><th>Fase</th><th>Entrada</th><th>Salida</th><th>Módulos</th></tr></thead>
<tbody>{tabla_fases}</tbody></table>
{nota("<b>Manejo de errores:</b> en cada fase los errores se reportan con la fase, la línea, la columna y una "
      "descripción. El pipeline acumula todos los errores de una fase antes de abortar, y el código de salida indica "
      "la fase que falló (1 = léxico/sintáctico, 2 = semántico, 3 = ejecución).")}
<p>Estructura del repositorio:</p>
{codigo('''PROGRAMACION-PROYECTOS-BASE-2/producto integrador/
├── src/
│   ├── main.py               # punto de entrada: integra todas las fases
│   ├── tokens.py             # diccionario de tokens (semestre anterior)
│   ├── lexer.py              # fase 1: análisis léxico
│   ├── parser.py             # fase 2: análisis sintáctico, errores y recuperación
│   ├── ast_nodes.py          # nodos del AST
│   ├── ast_builder.py        # árbol de ANTLR -> AST
│   ├── symbol_table.py       # tabla de símbolos con alcances
│   ├── semantic_analyzer.py  # fase 3: análisis semántico
│   ├── codegen.py            # fase 4: código intermedio (cuartetos / tercetos)
│   ├── codegen_python.py     # traducción de los cuartetos a Python
│   ├── sql_runtime.py        # soporte en ejecución del programa generado
│   ├── errors.py             # manejo unificado de errores
│   ├── utils.py              # impresión del AST y tablas
│   └── generated/            # SQLLexer.py, SQLParser.py, ... (ANTLR 4.13.1)
├── grammar/SQL.g4            # gramática formal
├── tests/valid/              # 6 programas válidos
├── tests/invalid/            # 6 programas con errores
├── tests/test_runner.py      # suite de pruebas
├── tests/salida/             # archivos generados por el traductor en las pruebas
├── docs/                     # este documento, diagramas y decisiones de diseño
└── examples/entrada | salida # ejemplos y lo que genera el traductor''', "Estructura del proyecto")}

{h1(5, "Implementación", "s5")}
{h2("5.1", "Parser y Construcción del AST", "s5-1")}
<p><b>Estrategia:</b> el analizador sintáctico es el parser LL(*) que ANTLR 4 genera a partir de
<code>SQL.g4</code>. Cada regla de la gramática corresponde a un método del parser y produce un nodo del árbol de
análisis. Las expresiones usan recursión izquierda; ANTLR la resuelve por el orden de las alternativas, que define la
precedencia de operadores (multiplicación antes que suma, comparación antes que <code>NOT</code>, <code>AND</code> antes
que <code>OR</code>).</p>
<p><b>Errores y recuperación.</b> <code>parser.py</code> sustituye la estrategia de errores de ANTLR por una subclase
que redacta los mensajes en español con el token esperado y el encontrado. La recuperación es la de ANTLR: inserción o
eliminación de un token cuando eso basta para continuar y, si no, sincronización con el conjunto FOLLOW de la regla. En
la gramática el <code>;</code> es opcional, así que <code>parser.py</code> verifica al final que cada sentencia lo tenga.</p>
{codigo(fuente(parser_sql.EstrategiaErrores.reportMissingToken) + "\n" + fuente(parser_sql.EstrategiaErrores.reportUnwantedToken),
        "parser.py — mensajes de error para un token faltante y para un token de más")}
<p><b>Construcción del AST.</b> El árbol de ANTLR guarda todos los tokens; <code>ast_builder.py</code> lo recorre y crea
nodos de <code>ast_nodes.py</code> que conservan solo lo significativo y la posición de cada elemento:</p>
{codigo(fuente(ast_builder.ConstructorAST.consulta)[:1500].rsplit(chr(10), 1)[0] + chr(10) + "        ...",
        "ast_builder.py — de querySpecification (ANTLR) al nodo Consulta del AST")}
{codigo('''@dataclass(kw_only=True)
class Nodo:
    linea: int = 0
    columna: int = 0

@dataclass(kw_only=True)
class Expresion(Nodo):
    tipo: Optional[str] = field(default=None, compare=False)   # anotado por el semántico

@dataclass
class Binaria(Expresion):
    op: str              # + - * / % || = <> > < >= <= AND OR
    izq: Expresion
    der: Expresion

@dataclass
class Consulta(Nodo):
    items: list
    desde: list = field(default_factory=list)
    where: Optional[Expresion] = None
    group_by: list = field(default_factory=list)
    having: Optional[Expresion] = None
    ...''', "ast_nodes.py — algunos nodos del AST")}
<p>AST anotado (opción <code>--ast</code>) de
<code>SELECT nombre, salario * 1.1 AS nuevo FROM empleados WHERE salario &gt; 50000</code>; cada expresión muestra el
tipo que le asignó el análisis semántico:</p>
{codigo(ast_mini, "AST anotado con tipos")}
<p><b>Ambigüedad de BETWEEN.</b> En <code>x BETWEEN 1 AND 5 AND y = 2</code> la gramática permite que el límite
inferior sea <code>1 AND 5</code>. El constructor del AST compara el árbol con los tokens; si los límites no coinciden,
encierra <code>x BETWEEN 1 AND 5</code> entre paréntesis y vuelve a analizar la expresión.</p>

{h2("5.2", "Análisis Semántico y Tabla de Símbolos", "s5-2")}
<p>SQL tiene varios espacios de nombres, así que la tabla de símbolos guarda por separado el catálogo de relaciones
(tablas y vistas con sus columnas y tipos), las rutinas (funciones con parámetros y tipo de retorno, procedimientos,
triggers) y las variables. Las variables viven en una <b>pila de alcances</b>: el alcance 0 es el global y cada
<code>FUNCTION</code>, <code>PROCEDURE</code> o <code>TRIGGER</code> abre uno local para sus parámetros y sus
<code>DECLARE</code>. La búsqueda va del alcance más interno al global.</p>
{codigo(fuente(symbol_table.TablaSimbolos.entrar) + "\n" + fuente(symbol_table.TablaSimbolos.declarar_variable)
        + "\n" + fuente(symbol_table.TablaSimbolos.buscar_variable), "symbol_table.py — alcances de variables")}
<p>Para las consultas, cada <code>SELECT</code> abre un <b>marco</b> con las relaciones de su <code>FROM</code>.
Una columna se busca primero en el marco de su consulta y después en los de afuera (subconsultas correlacionadas); si
no aparece, se busca como variable. El tipo de cada expresión se calcula con un sistema de categorías (ENTERO, DECIMAL,
TEXTO, FECHA, BOOLEANO, NULL):</p>
{codigo(fuente(semantic_analyzer.AnalizadorSemantico.e_Binaria), "semantic_analyzer.py — tipo de una operación binaria")}
<p><b>Validaciones semánticas implementadas:</b></p>
<table class="tabla val"><thead><tr><th>Validación</th><th>Resultado</th></tr></thead><tbody>{tabla_val}</tbody></table>
<p>Tabla de símbolos real del programa <code>tests/valid/01_empresa_completa.sql</code>: los parámetros y la variable
<code>extra</code> pertenecen al alcance de su función, mientras que <code>tasa_isr</code> y <code>bono_base</code> son
globales.</p>
{codigo(compactar(entre(salida_v1, "+---", "Verificación de tipos"), (14, 10, 13, 18, 5, 34)), "Tabla de símbolos con alcances", "chico tabla")}

{h2("5.3", "Generación de Código Intermedio y Traducción a Python", "s5-3")}
<p>Como se vio en clase, el código intermedio es el puente entre el análisis y la síntesis: el AST (representación de
alto nivel) se baja a una secuencia lineal de <b>código de tres direcciones</b> (representación de bajo nivel) en
<b>cuartetos</b> <code>(operador, operando1, operando2, resultado)</code>. Por indicación del profesor, el proyecto no
incluye fase de optimización. La notación sigue las notas de clase:</p>
<ul class="bullets">
<li>Temporales <code>T1, T2, …</code> y <code>=</code> como asignación (la igualdad de SQL se escribe <code>==</code>).</li>
<li>Control de flujo con etiquetas explícitas: <code>SALTAR_SI_FALSO</code>, <code>SALTAR</code> y <code>ETIQUETA</code>.</li>
<li>Llamadas a funciones con <code>PARAM x</code>, <code>CALL p, n</code> y <code>RETURN y</code>.</li>
<li>Vista en <b>tercetos</b> <code>(operador, operando1, operando2)</code>, con referencias <code>(n)</code> a otras instrucciones.</li>
</ul>
<p>SQL es declarativo, así que las consultas se representan con operadores de <b>álgebra relacional</b> sobre
relaciones temporales <code>R1, R2, …</code>: <code>SCAN</code>, <code>FILTRAR</code> (σ), <code>AGRUPAR</code> (γ),
<code>PROYECTAR</code> (π), <code>JOIN_*</code>, <code>ORDENAR</code> y <code>LIMITAR</code>. Las expresiones que se
evalúan por fila forman bloques <code>E1, E2, …</code> de código de tres direcciones.</p>
{codigo(fuente(codegen.GeneradorIntermedio.case, quitar_doc=True), "codegen.py — un CASE se traduce con saltos y etiquetas")}
<p>Cuartetos generados para la consulta de la sección 5.1. Los cuartetos de expresiones van indentados dentro de su
bloque <code>DEF_EXPR … FIN_EXPR</code>:</p>
{codigo(cuartetos_mini, "Cuartetos de SELECT nombre, salario * 1.1 AS nuevo FROM empleados WHERE salario > 50000", "chico tabla")}
{codigo(tercetos_mini, "La misma sentencia en tercetos")}
<p><b>Traducción a Python.</b> <code>codegen_python.py</code> traduce cada cuarteto a una línea de Python. Las
operaciones se delegan a <code>sql_runtime.py</code> (<code>rt.mayor</code>, <code>rt.filtrar</code>, …) para respetar
la semántica de SQL: lógica de tres valores con <code>NULL</code>, división entera, restricciones y transacciones.
Python no tiene <code>goto</code>, así que el patrón de saltos del <code>CASE</code> se reconstruye como
<code>if/else</code>:</p>
{codigo(python_mini_s2, "Programa Python generado para la misma sentencia")}

{h2("5.4", "Manejo Unificado de Errores", "s5-4")}
<p>Todas las fases reportan a un <code>ErrorReporter</code> común. Cada error guarda la fase, la línea, la columna y el
mensaje; el reportero los acumula para mostrar todos los errores de una fase antes de abortar.</p>
{codigo(fuente(errors.CompilerError) + "\n" + fuente(errors.ErrorReporter).split("    def hay_errores")[0].rstrip()
        + "\n    ...", "errors.py — sistema unificado de reporte de errores")}
<p>En tiempo de ejecución, el programa generado corre cada sentencia por separado; si una falla (división entre cero,
llave duplicada, llave foránea inexistente, violación de <code>CHECK</code>), se reporta
<code>[EJECUCION] Línea L: mensaje</code> y las demás sentencias siguen ejecutándose.</p>

{h1(6, "Demostración Funcional", "s6")}
{h2("6.1", "Ejecución con Programa Válido Completo", "s6-1")}
<p><b>Entrada:</b> <code>tests/valid/01_empresa_completa.sql</code>. Es el programa válido complejo que pide la
especificación: funciones con parámetros y retorno (una de ellas recursiva), variables globales y locales, control de
flujo anidado (un <code>CASE</code> dentro de otro) y expresiones aritméticas y comparativas, además de
<code>JOIN</code>, <code>GROUP BY</code> y una subconsulta correlacionada.</p>
{codigo(leer(V1).split("SELECT factorial(5)")[0].split("-- Variables globales")[1].strip(), "tests/valid/01_empresa_completa.sql (primera parte)", "chico")}
{codigo("SELECT factorial(5)" + leer(V1).split("SELECT factorial(5)")[1].rstrip(), "tests/valid/01_empresa_completa.sql (segunda parte)", "chico")}
<p><b>Ejecución del pipeline completo</b> (<code>python src/main.py tests/valid/01_empresa_completa.sql --breve</code>):</p>
{codigo("$ python src/main.py tests/valid/01_empresa_completa.sql --breve\n" + fases_v1, "Fases 1 a 3: tokens, AST y análisis semántico sin errores", "chico tabla")}
{codigo(ejec_v1, "Ejecución del programa generado (fragmento)", "chico")}
{codigo(fin_v1, "Las variables globales no cambian al llamar a las funciones; fin de la ejecución", "chico")}
<p>Los resultados se verificaron a mano. Por ejemplo, Sofía gana 150 000 y tiene 12 años de antigüedad: su ISR es
150 000 × (0.10 + 0.05) = 22 500 y su bono, por el <code>CASE</code> anidado, es 500 × 4 = 2 000.</p>

{h2("6.2", "Errores Sintácticos Detectados", "s6-2")}
<p><b>Entrada:</b> <code>tests/invalid/02_errores_sintacticos.sql</code>, con paréntesis no balanceados, falta de punto
y coma, palabras clave faltantes o mal ubicadas y separadores faltantes. Las líneas marcadas con
<code>-- ESPERA PARSER</code> son las que <code>test_runner.py</code> espera que fallen.</p>
{codigo(leer("tests/invalid/02_errores_sintacticos.sql").split("=====\n\n", 1)[1].strip(), "tests/invalid/02_errores_sintacticos.sql", "chico")}
{codigo(errores(salidas_inv["02_errores_sintacticos"]), "Salida: un error por línea marcada; el parser se recupera y continúa", "chico")}
<p>Antes del parser, el analizador léxico detecta los símbolos que no pertenecen al lenguaje
(<code>tests/invalid/01_errores_lexicos.sql</code>):</p>
{codigo(errores(salidas_inv["01_errores_lexicos"]), "Errores léxicos", "chico")}

{h2("6.3", "Errores Semánticos y de Tipo", "s6-3")}
<p><b>Entrada:</b> <code>tests/invalid/03_errores_semanticos.sql</code>: identificadores no declarados, función
llamada con número incorrecto de argumentos, asignación a una función, redeclaraciones y reglas de SQL.</p>
{codigo(leer("tests/invalid/03_errores_semanticos.sql").split("=====\n\n", 1)[1].strip(), "tests/invalid/03_errores_semanticos.sql", "chico")}
{codigo(errores(salidas_inv["03_errores_semanticos"]), "Errores semánticos", "chico")}
<p><b>Entrada:</b> <code>tests/invalid/04_errores_tipo.sql</code>: operaciones inválidas entre tipos y retorno de tipo
incorrecto.</p>
{codigo(leer("tests/invalid/04_errores_tipo.sql").split("=====\n\n", 1)[1].strip(), "tests/invalid/04_errores_tipo.sql", "chico")}
{codigo(errores(salidas_inv["04_errores_tipo"]), "Errores de tipo", "chico")}
<p><b>Entrada:</b> <code>tests/invalid/05_variables_no_declaradas.sql</code>: los parámetros y las variables locales de
una función no existen fuera de ella.</p>
{codigo(leer("tests/invalid/05_variables_no_declaradas.sql").split("=====\n\n", 1)[1].strip(), "tests/invalid/05_variables_no_declaradas.sql", "chico")}
{codigo(errores(salidas_inv["05_variables_no_declaradas"]), "Identificadores no declarados y alcance", "chico")}
<p><b>Errores en tiempo de ejecución</b> (<code>tests/invalid/06_errores_ejecucion.sql</code>): el programa pasa las
tres fases de análisis, pero algunas sentencias fallan al ejecutarse.</p>
{codigo(errores(salidas_inv["06_errores_ejecucion"]), "Errores de ejecución: cada sentencia falla por separado", "chico")}

{h2("6.4", "Salida Generada", "s6-4")}
<p>Para cada archivo el traductor genera <code>&lt;nombre&gt;_intermedio.txt</code> (cuartetos y tercetos),
<code>&lt;nombre&gt;_generado.py</code> (el programa Python) y <code>&lt;nombre&gt;_salida.txt</code> (todo lo que se
imprimió). Estos son los de la función <code>bono</code> del programa de la sección 6.1, que tiene un
<code>CASE</code> anidado:</p>
{codigo(cuartetos_bono, "Cuartetos de CREATE FUNCTION bono (01_empresa_completa_intermedio.txt)", "chico tabla")}
{codigo(tercetos_bono, "Tercetos de la función bono: los saltos apuntan a números de instrucción", "chico")}
{codigo(python_bono, "Python generado para la función bono (01_empresa_completa_generado.py)", "chico")}
<p><b>Suite de pruebas.</b> <code>tests/test_runner.py</code> ejecuta el traductor sobre todos los archivos de
<code>tests/</code>. Los válidos deben compilar y ejecutarse sin errores; en los inválidos, cada línea marcada con
<code>-- ESPERA &lt;FASE&gt;</code> debe producir exactamente ese error y ningún otro:</p>
{codigo(pruebas.strip(), "python tests/test_runner.py", "chico")}

{h1(7, "Conclusiones", "s7")}
<div class="conclusion"><span class="ini" style="background:{EQUIPO[0][2]}">{EQUIPO[0][1]}</span><div><b>{EQUIPO[0][0]}</b>
<p>Retomar la gramática y el diccionario de tokens del semestre anterior me mostró la importancia de que la fase léxica
quede bien hecha: un detalle como el guion bajo de <code>AUTO_INCREMENT</code> afectaba a todas las fases siguientes.
Entendí también que la gramática no solo describe qué es válido, sino que define la precedencia y la forma del árbol que
reciben las demás fases.</p></div></div>
<div class="conclusion"><span class="ini" style="background:{EQUIPO[1][2]}">{EQUIPO[1][1]}</span><div><b>{EQUIPO[1][0]}</b>
<p>La generación de código intermedio fue la parte que unió todo: ver cómo una expresión se convierte en cuartetos con
temporales, y cómo un <code>CASE</code> se vuelve saltos y etiquetas como en las notas de clase, aclaró la diferencia
entre una representación de alto nivel y una de bajo nivel. El reto fue representar consultas declarativas con
operaciones de álgebra relacional y luego traducir los saltos a Python, que no tiene <code>goto</code>.</p></div></div>
<div class="conclusion"><span class="ini" style="background:{EQUIPO[2][2]}">{EQUIPO[2][1]}</span><div><b>{EQUIPO[2][0]}</b>
<p>Trabajar con el parser de ANTLR enseñó que reportar un error no basta: hay que decir dónde está y qué se esperaba,
y seguir analizando para mostrar todos los errores. Separar el árbol de ANTLR del AST hizo que el resto del compilador
fuera más simple, porque cada fase trabaja solo con lo que significa el programa y no con cada paréntesis.</p></div></div>
<div class="conclusion"><span class="ini" style="background:{EQUIPO[3][2]}">{EQUIPO[3][1]}</span><div><b>{EQUIPO[3][0]}</b>
<p>La tabla de símbolos y los alcances fueron los conceptos más interesantes: una misma variable puede llamarse igual
dentro y fuera de una función sin pisarse. Escribir las pruebas con errores intencionales, marcando la línea exacta donde
debe fallar cada una, ayudó a encontrar errores en cascada y a que los mensajes fueran claros.</p></div></div>
{h2("", "Trabajo Futuro", "s7-1")}
<ul class="futuro">
<li>Extender la gramática con <code>IF</code>, <code>WHILE</code>, <code>RETURN</code> y <code>EXEC</code> para ejecutar procedimientos.</li>
<li>Restringir en la gramática el límite inferior de <code>BETWEEN</code> y hacer obligatorio el <code>;</code>.</li>
<li>Agregar <code>CAST(x AS tipo)</code> y más funciones predefinidas.</li>
<li>Generar Python que use una base de datos real (SQLite) en lugar de tablas en memoria.</li>
<li>Agregar una fase de optimización del código intermedio (plegado de constantes, subexpresiones comunes).</li>
</ul>

{h1(8, "Referencias", "s8")}
<ol class="refs">
<li>Aho, A. V., Lam, M. S., Sethi, R. y Ullman, J. D. (2008). <i>Compiladores: principios, técnicas y herramientas</i> (2ª ed.). Pearson Educación.</li>
<li>Parr, T. (2013). <i>The Definitive ANTLR 4 Reference</i>. Pragmatic Bookshelf.</li>
<li>ANTLR Project. (2023). <i>ANTLR 4 Documentation</i> (versión 4.13.1). https://github.com/antlr/antlr4/blob/master/doc/index.md</li>
<li>Elmasri, R. y Navathe, S. B. (2016). <i>Fundamentals of Database Systems</i> (7ª ed.). Pearson.</li>
<li>Muñoz Quintero, D. A. (2026). <i>Notas de clase: Generación de código intermedio y máquinas virtuales; Tipos de representaciones intermedias</i>. Programación de Sistemas de Base 2, Universidad Autónoma de Tamaulipas.</li>
<li>Python Software Foundation. (2024). <i>dataclasses — Data Classes</i>. https://docs.python.org/3/library/dataclasses.html</li>
</ol>
<p class="cierre">Este documento se generó como entrega final del Proyecto Integrador Semestral.<br>
Universidad Autónoma de Tamaulipas · Programación de Sistemas de Base 2 · {PERIODO}</p>
"""


APELLIDOS = " · ".join(n.split()[0] for n, _, _ in EQUIPO)
CSS = f"""
@page {{
  size: letter; margin: 2.3cm 2cm 2.2cm 2cm;
  @top-left {{ content: "SQLexer — Transpilador SQL → Python"; font: 600 8pt Inter; color: #1f3a5f; }}
  @top-right {{ content: "Programación de Sistemas de Base 2 · UAT · {PERIODO}"; font: 8pt Inter; color: #6b7f95; }}
  @bottom-left {{ content: "{APELLIDOS}"; font: 8pt Inter; color: #6b7f95; }}
  @bottom-right {{ content: "Página " counter(page); font: 600 8.5pt Inter; color: #1f3a5f; }}
}}
@page portada {{ margin: 1.6cm 1.8cm;
  @top-left {{ content: none; }} @top-right {{ content: none; }}
  @bottom-left {{ content: none; }} @bottom-right {{ content: none; }} }}
body {{ font-family: Inter, sans-serif; font-size: 10pt; line-height: 1.5; color: #1d2733; }}
h1 {{ break-before: page; font-size: 17pt; color: #1f3a5f; border-bottom: 2.5px solid #1f5fae;
      padding-bottom: 5px; margin: 0 0 14px 0; }}
h1.primero {{ break-before: auto; }}
h1 .num {{ display: inline-block; background: #1f3a5f; color: white; width: 26px; text-align: center;
           border-radius: 5px; margin-right: 10px; font-size: 14pt; }}
h2 {{ font-size: 12.5pt; color: #1f5fae; margin: 18px 0 8px 0; break-after: avoid; }}
p {{ margin: 6px 0 8px 0; text-align: justify; }}
code {{ font-family: "DejaVu Sans Mono", monospace; font-size: 8.6pt; background: #eef2f7; padding: 0 2px; border-radius: 2px; }}
figure {{ margin: 10px 0 12px 0; }}
figure.codigo pre {{ font-family: "DejaVu Sans Mono", monospace; font-size: 7.6pt; line-height: 1.32;
  background: #f6f8fb; border: 1px solid #d8e0ea; border-left: 4px solid #1f5fae; border-radius: 4px;
  padding: 8px 10px; margin: 0; white-space: pre-wrap; word-break: break-all; }}
figure.codigo.chico pre {{ font-size: 6.6pt; line-height: 1.28; }}
figure.codigo.tabla pre {{ white-space: pre; word-break: normal; font-size: 6.4pt; }}
figure.codigo.tabla {{ break-inside: avoid; }}
figcaption {{ font-size: 8pt; color: #6b7f95; text-align: center; font-style: italic; margin-top: 4px; }}
figure.imagen {{ text-align: center; break-inside: avoid; }}
table.tabla {{ width: 100%; border-collapse: collapse; font-size: 8.6pt; margin: 8px 0 12px 0; }}
table.tabla th {{ background: #1f3a5f; color: white; text-align: left; padding: 5px 7px; }}
table.tabla td {{ border-bottom: 1px solid #dde4ec; padding: 4px 7px; vertical-align: top; }}
table.tabla tr:nth-child(even) td {{ background: #f6f8fb; }}
table.val td.err {{ color: #a33a32; font-weight: 600; white-space: nowrap; }}
.nota {{ border-left: 4px solid #0f7b6c; background: #e9f5f2; padding: 8px 12px; margin: 12px 0; border-radius: 3px; }}
ul.bullets li, ol.objetivos li, ul.futuro li {{ margin-bottom: 5px; }}
ol.objetivos {{ padding-left: 20px; }}
.conclusion {{ display: flex; gap: 12px; margin: 10px 0 14px 0; break-inside: avoid; }}
.conclusion .ini {{ flex: none; width: 34px; height: 34px; border-radius: 50%; color: white; font-weight: 700;
  font-size: 10pt; text-align: center; line-height: 34px; }}
.conclusion p {{ margin: 3px 0; }}
ol.refs li {{ margin-bottom: 7px; }}
.cierre {{ text-align: center; color: #6b7f95; font-size: 8.5pt; margin-top: 30px; }}
"""

CSS_PORTADA = CSS + """
.banda { background: #13263f; color: white; border-radius: 6px; padding: 14px; text-align: center; }
.banda .u { font-weight: 700; font-size: 13pt; letter-spacing: .5px; }
.banda .f { color: #8fb6e6; font-size: 9pt; margin-top: 3px; }
.logo { background: #13263f; color: white; margin-top: 14px; border-radius: 6px; padding: 26px 0 20px 0;
        text-align: center; border-top: 6px solid #1f5fae; border-bottom: 6px solid #0f7b6c; }
.logo .llaves { font-family: "DejaVu Sans Mono"; font-size: 30pt; font-weight: 700; }
.logo .sub { color: #8fb6e6; font-size: 9.5pt; letter-spacing: 2px; margin-top: 6px; }
.titulo { text-align: center; margin-top: 26px; }
.titulo .t1 { font-size: 34pt; font-weight: 800; color: #13263f; }
.titulo .t2 { font-size: 17pt; color: #1f5fae; border-bottom: 2px solid #1f5fae; display: inline-block;
              padding: 0 30px 6px 30px; }
.titulo .t3 { font-size: 12.5pt; color: #1f5fae; margin-top: 14px; }
table.datos { width: 100%; margin-top: 22px; border-collapse: collapse; font-size: 9pt;
              border: 1px solid #d8e0ea; border-radius: 5px; }
table.datos td { padding: 6px 9px; border-bottom: 1px solid #e4e9f0; }
table.datos td.k { background: #eef2f7; color: #6b7f95; font-weight: 600; width: 16%; }
.equipo-t { text-align: center; color: #6b7f95; font-weight: 700; font-size: 9pt; letter-spacing: 1px; margin-top: 24px; }
.equipo { display: flex; flex-wrap: wrap; gap: 14px 30px; justify-content: center; margin-top: 12px; }
.miembro { display: flex; align-items: center; gap: 10px; width: 44%; }
.miembro .ini { width: 34px; height: 34px; border-radius: 50%; color: white; font-weight: 700; text-align: center;
                line-height: 34px; font-size: 10pt; flex: none; }
.miembro b { font-size: 10pt; color: #13263f; }
.toc-t { text-align: center; font-size: 15pt; font-weight: 800; color: #13263f; letter-spacing: 1px; margin: 10px 0 22px 0; }
.toc .e1 { display: flex; font-weight: 700; font-size: 11pt; color: #13263f; margin-top: 12px; }
.toc .e2 { display: flex; font-size: 10pt; color: #33475c; margin: 4px 0 0 34px; }
.toc .n { display: inline-block; width: 26px; color: #1f5fae; }
.toc .dots { flex: 1; border-bottom: 1.5px dotted #9aabbd; margin: 0 6px 4px 6px; }
.toc .p { width: 26px; text-align: right; }
"""


html_contenido = f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body>" \
    + CONTENIDO.replace('<h1 id="s1">', '<h1 id="s1" class="primero">', 1) + "</body></html>"
doc = weasyprint.HTML(string=html_contenido, base_url=DOCS).render()
paginas = {}
for i, pagina in enumerate(doc.pages, 1):
    for ancla in pagina.anchors:
        paginas.setdefault(ancla, i)
buf_contenido = io.BytesIO()
doc.write_pdf(buf_contenido)

entradas = []
for nivel, ident, titulo in TOC:
    if nivel == 1:
        num, texto = titulo.split("&nbsp;&nbsp;")
        entradas.append(f'<div class="e1"><span class="n">{num}</span>{texto}<span class="dots"></span>'
                        f'<span class="p">{paginas[ident]}</span></div>')
    else:
        entradas.append(f'<div class="e2">■&nbsp; {titulo.strip()}<span class="dots"></span>'
                        f'<span class="p">{paginas[ident]}</span></div>')

miembros = "".join(f'<div class="miembro"><span class="ini" style="background:{c}">{i}</span><b>{n}</b></div>'
                   for n, i, c in EQUIPO)
PORTADA = f"""
<div class="banda"><div class="u">UNIVERSIDAD AUTÓNOMA DE TAMAULIPAS</div>
<div class="f">Facultad de Ingeniería Tampico · Ingeniería en Sistemas Computacionales</div></div>
<div class="logo"><div class="llaves">SQL → {{ }}</div><div class="sub">LEXER · PARSER · AST · SEMÁNTICO · CÓDIGO INTERMEDIO</div></div>
<div class="titulo"><div class="t1">SQLexer</div><div class="t2">Transpilador de SQL a Python</div>
<div class="t3">Proyecto Integrador Semestral — Programación de Sistemas de Base 2</div></div>
<table class="datos">
<tr><td class="k">Semestre</td><td>{PERIODO}</td><td class="k">Materia</td><td>Programación de Sistemas de Base 2</td></tr>
<tr><td class="k">Institución</td><td>Universidad Autónoma de Tamaulipas</td><td class="k">Fecha</td><td>{FECHA}</td></tr>
<tr><td class="k">Profesor</td><td>{PROFESOR}</td><td class="k">Repositorio</td><td>{REPO_URL}<br>carpeta: {CARPETA}/</td></tr>
</table>
<div class="equipo-t">INTEGRANTES DEL EQUIPO</div>
<div class="equipo">{miembros}</div>
<div style="break-before: page"></div>
<div class="toc-t">TABLA DE CONTENIDO</div>
<div class="toc">{"".join(entradas)}</div>
"""
html_portada = f"<html><head><meta charset='utf-8'><style>{CSS_PORTADA}" \
    "body {{ page: portada; }}</style></head><body>".replace("{{", "{").replace("}}", "}") + PORTADA + "</body></html>"
buf_portada = io.BytesIO()
weasyprint.HTML(string=html_portada, base_url=DOCS).write_pdf(buf_portada)

escritor = PdfWriter()
for buf in (buf_portada, buf_contenido):
    for pagina in PdfReader(buf).pages:
        escritor.add_page(pagina)
escritor.add_metadata({"/Title": "SQLexer — Transpilador de SQL a Python (entregable final)",
                       "/Author": ", ".join(n for n, _, _ in EQUIPO)})
destino = os.path.join(DOCS, "entregable_final.pdf")
with open(destino, "wb") as f:
    escritor.write(f)
n_portada = len(PdfReader(io.BytesIO(buf_portada.getvalue())).pages)
print(f"PDF generado: {destino}")
print(f"  portada e índice: {n_portada} páginas sin número; contenido: {len(doc.pages)} páginas numeradas")
