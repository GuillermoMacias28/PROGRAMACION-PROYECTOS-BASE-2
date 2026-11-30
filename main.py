"""
main.py — Punto de entrada del transpilador SQL -> Python (SQLexer)
====================================================================

Pipeline:
    archivo .sql
      -> FASE 1  Análisis léxico      (lexer.py + generated/SQLLexer.py)
      -> FASE 2  Análisis sintáctico  (parser.py + generated/SQLParser.py) -> AST (ast_builder.py)
      -> FASE 3  Análisis semántico   (semantic_analyzer.py + symbol_table.py) -> AST anotado
      -> FASE 4  Código intermedio    (codegen.py: cuartetos / tercetos)
                 y traducción a Python (codegen_python.py)
      -> Ejecución del programa Python generado (sql_runtime.py)

Uso:
    python src/main.py tests/valid/01_empresa_completa.sql
    python src/main.py archivo.sql --tokens --ast --tercetos
    python src/main.py archivo.sql --no-ejecutar -o salida/

Opciones:
    --tokens        muestra la lista de tokens
    --arbol         muestra el árbol de análisis de ANTLR
    --ast           muestra el AST anotado con tipos
    --tercetos      muestra también los tercetos
    --breve         no imprime la tabla completa de cuartetos
    --no-ejecutar   solo traduce (no corre el programa generado)
    -o CARPETA      carpeta para los archivos de salida (por omisión: salida/)

Archivos de salida:
    <nombre>_intermedio.txt   cuartetos y tercetos
    <nombre>_generado.py      programa Python equivalente
    <nombre>_salida.txt       todo lo que se imprimió (incluida la ejecución)

Código de salida: 0 = correcto, 1 = errores léxicos/sintácticos,
                  2 = errores semánticos, 3 = errores de ejecución
"""

import io
import os
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.join(AQUI, "generated"))      # lexer y parser generados por ANTLR

from antlr4.tree.Trees import Trees  # noqa: E402

from ast_builder import ConstructorAST  # noqa: E402
from codegen import GeneradorIntermedio, listado_tercetos, tabla_cuadruplos  # noqa: E402
from codegen_python import GeneradorPython  # noqa: E402
from errors import ErrorReporter  # noqa: E402
from lexer import analizar_lexico, imprimir_tokens  # noqa: E402
from parser import analizar_sintactico  # noqa: E402
from semantic_analyzer import AnalizadorSemantico  # noqa: E402
from utils import arbol_ast, tabla_texto, titulo  # noqa: E402


class Duplicador(io.TextIOBase):
    """Escribe en la consola y además guarda todo para <nombre>_salida.txt."""
    def __init__(self, original):
        self.original = original
        self.buffer_texto = io.StringIO()

    def write(self, s):
        self.original.write(s)
        self.buffer_texto.write(s)
        return len(s)

    def flush(self):
        self.original.flush()


def compilar(fuente, nombre, opciones, carpeta_salida):
    """Corre todas las fases. Regresa (codigo_de_salida, ruta_python_o_None)."""
    reporter = ErrorReporter()

    # ---------------- FASE 1: léxico ----------------
    titulo("FASE 1: ANÁLISIS LÉXICO")
    tokens, flujo = analizar_lexico(fuente, reporter)
    print(f"Tokens reconocidos: {len(tokens)}")
    if opciones["tokens"]:
        imprimir_tokens(tokens)
    if reporter.hay_errores("LEXICO"):
        print(f"Errores léxicos: {len(reporter.de_fase('LEXICO'))}")
    else:
        print("Tokens generados correctamente.")

    # ---------------- FASE 2: sintáctico + AST ----------------
    titulo("FASE 2: ANÁLISIS SINTÁCTICO")
    arbol = analizar_sintactico(flujo, reporter)
    if opciones["arbol"]:
        print(Trees.toStringTree(arbol, None, arbol.parser))
    if reporter.hay_errores():
        print("\nSe encontraron errores. El parser se recuperó después de cada uno y siguió")
        print("analizando, así que se muestran todos los errores del archivo:\n")
        reporter.imprimir()
        print(f"\nCompilación fallida: {len(reporter)} error(es) léxicos/sintácticos.")
        return 1, None
    programa = ConstructorAST().construir(arbol)
    print("Sin errores sintácticos.")
    print(f"AST construido: Programa con {len(programa.sentencias)} sentencia(s).")

    # ---------------- FASE 3: semántico ----------------
    titulo("FASE 3: ANÁLISIS SEMÁNTICO")
    semantico = AnalizadorSemantico(reporter)
    semantico.analizar(programa)
    print("Tabla de símbolos:")
    print(tabla_texto(("Nombre", "Categoría", "Tipo", "Alcance", "Línea", "Detalle"),
                      semantico.tabla.filas(), (24, 13, 14, 22, 5, 60)))
    if opciones["ast"]:
        print("\nAST anotado con tipos:")
        print("\n".join(arbol_ast(programa, con_tipos=True)))
    if reporter.hay_errores():
        print("\nErrores semánticos:\n")
        reporter.imprimir()
        print(f"\nCompilación fallida: {len(reporter)} error(es) semánticos.")
        return 2, None
    print("Verificación de tipos: CORRECTA")
    print("Verificación de alcance y declaraciones: CORRECTA")

    # ---------------- FASE 4: código intermedio + Python ----------------
    titulo("FASE 4: GENERACIÓN DE CÓDIGO INTERMEDIO (cuartetos)")
    generador = GeneradorIntermedio()
    codigo = generador.generar(programa)
    c = generador.cont
    print(f"Cuartetos generados: {len(codigo)}  (temporales T: {c['T']}, etiquetas L: {c['L']}, "
          f"relaciones R: {c['R']}, bloques E: {c['E']})\n")
    cuartetos = tabla_cuadruplos(codigo)
    tercetos = listado_tercetos(codigo)
    if not opciones["breve"]:
        print(cuartetos)
    if opciones["tercetos"]:
        print("\nTercetos:\n" + tercetos)

    titulo("TRADUCCIÓN DEL CÓDIGO INTERMEDIO A PYTHON")
    os.makedirs(carpeta_salida, exist_ok=True)
    ruta_src = os.path.relpath(AQUI, os.path.abspath(carpeta_salida))
    python = GeneradorPython(nombre + ".sql", ruta_src).generar(codigo)
    compile(python, "<generado>", "exec")       # el código generado debe ser Python válido
    ruta_ci = os.path.join(carpeta_salida, nombre + "_intermedio.txt")
    ruta_py = os.path.join(carpeta_salida, nombre + "_generado.py")
    with open(ruta_ci, "w", encoding="utf-8") as f:
        f.write(f"Archivo fuente: {nombre}.sql\n\nCódigo intermedio (cuartetos): {len(codigo)} instrucciones\n\n"
                f"{cuartetos}\n\nTercetos de los bloques de expresión\n\n{tercetos}\n")
    with open(ruta_py, "w", encoding="utf-8") as f:
        f.write(python)
    print(f"Código Python generado: {python.count(chr(10))} líneas (sintaxis verificada).")
    print(f"  {ruta_ci}\n  {ruta_py}")
    return 0, ruta_py


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    # En Windows, al redirigir la salida a un archivo la consola usa cp1252;
    # se fuerza UTF-8 para que los acentos y los caracteres del árbol no fallen.
    for flujo in (sys.stdout, sys.stderr):
        try:
            flujo.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    archivos = []
    opciones = {k: False for k in ("tokens", "arbol", "ast", "tercetos", "breve", "no-ejecutar")}
    carpeta_salida = os.path.join(os.path.dirname(AQUI), "salida")
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "-o":
            carpeta_salida = argv[i + 1]
            i += 1
        elif a.startswith("--") and a[2:] in opciones:
            opciones[a[2:]] = True
        else:
            archivos.append(a)
        i += 1
    if len(archivos) != 1:
        print(__doc__)
        return 64
    ruta = archivos[0]
    if not os.path.exists(ruta):
        print(f"Error: no se encontró el archivo '{ruta}'")
        return 66
    with open(ruta, encoding="utf-8") as f:
        fuente = f.read()
    nombre = os.path.splitext(os.path.basename(ruta))[0]

    salida_original = sys.stdout
    sys.stdout = Duplicador(salida_original)
    try:
        print("=" * 70)
        print("  SQLexer — TRANSPILADOR SQL -> PYTHON")
        print(f"  Archivo: {ruta}")
        print("=" * 70)
        codigo, ruta_py = compilar(fuente, nombre, opciones, carpeta_salida)

        if codigo == 0 and not opciones["no-ejecutar"]:
            titulo("EJECUCIÓN DEL PROGRAMA GENERADO")
            entorno = dict(os.environ, PYTHONIOENCODING="utf-8")
            resultado = subprocess.run([sys.executable, ruta_py], capture_output=True, text=True,
                                       encoding="utf-8", env=entorno)
            print(resultado.stdout, end="")
            if resultado.stderr:
                print(resultado.stderr, end="")
            if "0 con error." not in resultado.stdout:
                codigo = 3
        print(f"\nCódigo de salida: {codigo}")
    finally:
        texto = sys.stdout.buffer_texto.getvalue()
        sys.stdout = salida_original
    os.makedirs(carpeta_salida, exist_ok=True)
    with open(os.path.join(carpeta_salida, nombre + "_salida.txt"), "w", encoding="utf-8") as f:
        f.write(texto)
    return codigo


if __name__ == "__main__":
    sys.exit(main())
