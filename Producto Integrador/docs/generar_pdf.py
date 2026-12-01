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
CARPETA = "Producto Integrador"
TMP = tempfile.mkdtemp()

EQUIPO = [
    ("Jiménez Blanco José Antonio", "2181270004"),
    ("Macías Tijerina Guillermo Antonio", "2203339010"),
    ("Pecero Acevedo Héctor Humberto", "2203330156"),
    ("Ponce Medina Ángel", "2203330157"),
]
PROFESOR = "Dante Adolfo Muñoz Quintero"
PERIODO = "Otoño 2026"
FECHA = "1 de diciembre de 2026"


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
    if "tabla" in clase and texto.count("\n") > 45:
        clase += " larga"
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
    return f'<h1 id="{ident}">{num}. {titulo}</h1>'


def h2(num, titulo, ident):
    TOC.append((2, ident, f"{num} {titulo}"))
    return f'<h2 id="{ident}">{num} {titulo}</h2>'


def nota(texto, clase="info"):
    return f'<p>{texto}</p>'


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
tabla_val = "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in validaciones)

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
{nota("El resultado es un traductor que analiza, valida, traduce y ejecuta programas SQL con tablas, "
      "restricciones, consultas con JOIN y subconsultas, funciones recursivas, transacciones y permisos. Se probó con "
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
<figure class="imagen"><img src="file://{DOCS}/grammar_diagram.png" style="width:72%">
<figcaption>Árbol de producciones de la gramática SQL</figcaption></figure>

{h1(4, "Arquitectura del Compilador", "s4")}
<p>El traductor está organizado como un pipeline de fases secuenciales. Cada fase recibe la representación que
produjo la anterior, la transforma y puede reportar errores al módulo unificado <code>errors.py</code>. Si una fase
encuentra errores, se muestran todos y la compilación se detiene antes de la siguiente fase.</p>
<figure class="imagen"><img src="file://{DOCS}/architecture.png" style="width:70%">
<figcaption>Arquitectura del transpilador</figcaption></figure>
<table class="tabla"><thead><tr><th>Fase</th><th>Entrada</th><th>Salida</th><th>Módulos</th></tr></thead>
<tbody>{tabla_fases}</tbody></table>
{nota("<b>Manejo de errores:</b> en cada fase los errores se reportan con la fase, la línea, la columna y una "
      "descripción. El pipeline acumula todos los errores de una fase antes de abortar, y el código de salida indica "
      "la fase que falló (1 = léxico/sintáctico, 2 = semántico, 3 = ejecución).")}
<p>Estructura del repositorio:</p>
{codigo('''PROGRAMACION-PROYECTOS-BASE-2/Producto Integrador/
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
        "parser.py: mensajes de error para un token faltante y para un token de más")}
<p><b>Construcción del AST.</b> El árbol de ANTLR guarda todos los tokens; <code>ast_builder.py</code> lo recorre y crea
nodos de <code>ast_nodes.py</code> que conservan solo lo significativo y la posición de cada elemento:</p>
{codigo(fuente(ast_builder.ConstructorAST.consulta)[:1500].rsplit(chr(10), 1)[0] + chr(10) + "        ...",
        "ast_builder.py: de querySpecification (ANTLR) al nodo Consulta del AST")}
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
    ...''', "ast_nodes.py: algunos nodos del AST")}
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
        + "\n" + fuente(symbol_table.TablaSimbolos.buscar_variable), "symbol_table.py: alcances de variables")}
<p>Para las consultas, cada <code>SELECT</code> abre un <b>marco</b> con las relaciones de su <code>FROM</code>.
Una columna se busca primero en el marco de su consulta y después en los de afuera (subconsultas correlacionadas); si
no aparece, se busca como variable. El tipo de cada expresión se calcula con un sistema de categorías (ENTERO, DECIMAL,
TEXTO, FECHA, BOOLEANO, NULL):</p>
{codigo(fuente(semantic_analyzer.AnalizadorSemantico.e_Binaria), "semantic_analyzer.py: tipo de una operación binaria")}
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
{codigo(fuente(codegen.GeneradorIntermedio.case, quitar_doc=True), "codegen.py: un CASE se traduce con saltos y etiquetas")}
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
        + "\n    ...", "errors.py: sistema unificado de reporte de errores")}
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
<p>Al terminar el proyecto tenemos un traductor que lee un archivo con instrucciones de SQL, revisa que estén bien
escritas y que tengan sentido, las convierte a código intermedio y al final genera un programa en Python que da los
mismos resultados. Lo probamos con programas correctos y con programas que tienen errores a propósito, y en todos los
casos se comportó como esperábamos. A continuación, cada integrante comparte lo que aprendió.</p>
<p><b>{EQUIPO[0][0]}.</b> Este proyecto me ayudó a entender que un traductor no se hace de un solo paso, sino por
partes que dependen unas de otras. Como retomamos el analizador léxico del semestre pasado, me di cuenta de que un error
pequeño en esa parte, como una letra de más en una palabra reservada, afecta todo lo que viene después. También aprendí a
leer y corregir una gramática y a probar cada cambio antes de seguir avanzando.</p>
<p><b>{EQUIPO[1][0]}.</b> Lo que más me costó fue la generación de código intermedio, pero también fue lo que más me
ayudó a entender cómo un programa pasa de un lenguaje a otro. Ver una instrucción de SQL convertida paso a paso en
operaciones sencillas, y después en un programa de Python que da los mismos resultados, hizo que lo que vimos en clase
tuviera sentido. Me quedo con la importancia de probar con muchos ejemplos y revisar los resultados a mano.</p>
<p><b>{EQUIPO[2][0]}.</b> Al trabajar en el análisis sintáctico entendí que no basta con avisar que hay un error: hay que
decir en qué línea está y qué se esperaba, para que quien escribió el programa lo pueda corregir rápido. También me gustó
que el traductor siga revisando después de encontrar un error y muestre todos los problemas de una vez. Dividir el
proyecto en partes y repartirlas entre el equipo hizo que fuera más fácil avanzar.</p>
<p><b>{EQUIPO[3][0]}.</b> La parte del análisis semántico me enseñó que un programa puede estar bien escrito y aun así no
tener sentido, por ejemplo, cuando se intenta sumar un texto con un número o se usa una variable que nunca se declaró.
Me pareció interesante que una variable pueda llamarse igual dentro y fuera de una función sin que se mezclen. Hacer
pruebas con errores a propósito nos ayudó a encontrar fallas que no habíamos notado.</p>
{h2("", "Trabajo futuro", "s7-1")}
<ul class="futuro">
<li>Agregar a la gramática instrucciones como <code>IF</code>, <code>WHILE</code> y <code>EXEC</code> para poder ejecutar procedimientos.</li>
<li>Corregir en la gramática el caso de <code>BETWEEN</code> y hacer obligatorio el punto y coma.</li>
<li>Que el programa generado trabaje con una base de datos real en lugar de tablas en memoria.</li>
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
"""


CSS = """
@page {
  size: letter; margin: 2.5cm 2.5cm 2.5cm 2.5cm;
  @bottom-right { content: counter(page); font: 10pt Carlito; }
}
@page portada { @bottom-right { content: none; } }
body { font-family: Carlito, Calibri, sans-serif; font-size: 11.5pt; line-height: 1.4; color: #000; }
h1 { font-size: 15pt; font-weight: bold; margin: 26px 0 10px 0; break-after: avoid; }
h1.primero { margin-top: 0; }
h2 { font-size: 12.5pt; font-weight: bold; margin: 16px 0 6px 0; break-after: avoid; }
p { margin: 0 0 9px 0; text-align: justify; orphans: 3; widows: 3; }
figcaption { break-before: avoid; }
code { font-family: "Liberation Mono", "Courier New", monospace; font-size: 9.5pt; }
figure { margin: 8px 0 12px 0; }
figure.codigo pre { font-family: "Liberation Mono", "Courier New", monospace; font-size: 8pt; line-height: 1.25;
  border: 0.75pt solid #999; padding: 6px 8px; margin: 0; white-space: pre-wrap; word-break: break-all; }
figure.codigo.chico pre { font-size: 7pt; }
figure.codigo.tabla pre { white-space: pre; word-break: normal; font-size: 6.6pt; }
figcaption { font-size: 9.5pt; font-style: italic; text-align: center; margin-top: 4px; }
figure.imagen { text-align: center; break-inside: avoid; }
table.tabla { width: 100%; margin-left: auto; margin-right: auto; border-collapse: collapse; font-size: 10pt; margin: 6px 0 12px 0; }
table.tabla tr { break-inside: avoid; }
table.tabla th, table.tabla td { border: 0.75pt solid #000; padding: 3px 6px; vertical-align: top; text-align: left; }
table.tabla th { background: #e7e6e6; font-weight: bold; }
table.tabla td code { font-size: 8.5pt; }
table.val td.err { white-space: nowrap; }
ul, ol { margin: 4px 0 10px 0; padding-left: 26px; }
li { margin-bottom: 4px; text-align: justify; }
ol.refs li { margin-bottom: 7px; }
"""

CSS_PORTADA = CSS + """
@page cubierta { margin: 2.5cm; border: 1.5pt solid #757171; padding: 1cm; @bottom-right { content: none; } }
.portada { page: cubierta; position: relative; height: 20.6cm; text-align: center; font-size: 12pt; line-height: 1.45; color: #3a3838; }
.portada .u { font-size: 17pt; font-weight: bold; }
.portada .regla { border-top: 1pt solid #aeaaaa; width: 60%; margin: 16px auto; }
.portada .t { font-size: 24pt; font-weight: bold; margin-top: 2.2cm; }
.portada .st { font-size: 13pt; margin-top: 6px; }
.portada .datos { margin-top: 2.2cm; }
.portada .et { font-weight: bold; margin-top: 14px; }
.portada table { margin: 2px auto 0 auto; border-collapse: collapse; }
.portada table td { padding: 0 10px; text-align: left; }
.portada table td.m { color: #757171; }
.portada .pie { position: absolute; left: 0; right: 0; bottom: 0; }
.indice { page: portada; }
.toc-t { font-size: 15pt; font-weight: bold; margin: 0 0 16px 0; }
.toc .e1, .toc .e2 { display: flex; font-size: 11.5pt; margin-top: 6px; }
.toc .e1 { font-weight: bold; margin-top: 10px; }
.toc .e2 { margin-left: 22px; }
.toc .dots { flex: 1; border-bottom: 1px dotted #000; margin: 0 4px 5px 4px; }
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
        entradas.append(f'<div class="e1">{num}. {texto}<span class="dots"></span>'
                        f'<span class="p">{paginas[ident]}</span></div>')
    else:
        entradas.append(f'<div class="e2">{titulo.strip()}<span class="dots"></span>'
                        f'<span class="p">{paginas[ident]}</span></div>')

miembros = "".join(f"<tr><td>{n}</td><td class='m'>{m}</td></tr>" for n, m in EQUIPO)
PORTADA = f"""
<div class="portada">
<div class="u">Universidad Autónoma de Tamaulipas</div>
<div>Facultad de Ingeniería Tampico</div>
<div>Ingeniería en Sistemas Computacionales</div>
<div class="t">SQLexer: Transpilador de SQL a Python</div>
<div class="regla"></div>
<div class="st">Proyecto Integrador<br>Programación de Sistemas de Base 2<br>Semestre {PERIODO}</div>
<div class="datos">
<div class="et">Profesor</div>
<div>{PROFESOR}</div>
<div class="et">Integrantes</div>
<table>{miembros}</table>
<div class="et">Repositorio</div>
<div style="font-size:10.5pt">{REPO_URL}<br>Carpeta: {CARPETA}</div>
</div>
<div class="pie">Tampico, Tamaulipas, a {FECHA}</div>
</div>
<div class="indice">
<div class="toc-t">Índice</div>
<div class="toc">{"".join(entradas)}</div>
</div>
"""
html_portada = f"<html><head><meta charset='utf-8'><style>{CSS_PORTADA}" \
    "</style></head><body>" + PORTADA + "</body></html>"
buf_portada = io.BytesIO()
weasyprint.HTML(string=html_portada, base_url=DOCS).write_pdf(buf_portada)

escritor = PdfWriter()
for buf in (buf_portada, buf_contenido):
    for pagina in PdfReader(buf).pages:
        escritor.add_page(pagina)
escritor.add_metadata({"/Title": "SQLexer — Transpilador de SQL a Python (entregable final)",
                       "/Author": ", ".join(n for n, _ in EQUIPO)})
destino = os.path.join(DOCS, "entregable_final.pdf")
with open(destino, "wb") as f:
    escritor.write(f)
n_portada = len(PdfReader(io.BytesIO(buf_portada.getvalue())).pages)
print(f"PDF generado: {destino}")
print(f"  portada e índice: {n_portada} páginas sin número; contenido: {len(doc.pages)} páginas numeradas")
