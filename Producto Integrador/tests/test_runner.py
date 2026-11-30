"""Suite de pruebas: corre el traductor sobre tests/valid y tests/invalid.

En tests/invalid cada línea marcada con "-- ESPERA <FASE>" debe producir ese error.
Uso: python tests/test_runner.py [-v]
"""

import os
import re
import subprocess
import sys
from collections import Counter

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAIN = os.path.join(RAIZ, "src", "main.py")
SALIDA = os.path.join(RAIZ, "tests", "salida")      # archivos que genera el traductor para cada prueba

PATRON_ESPERA = re.compile(r"--\s*ESPERA\s+(LEXICO|PARSER|SEMANTICO|EJECUCION)(?:\s+x(\d+))?")
PATRON_ERROR = re.compile(r"\[(LEXICO|PARSER|SEMANTICO|EJECUCION)\] Línea (\d+)")


def esperados(ruta):
    cuenta = Counter()
    with open(ruta, encoding="utf-8") as f:
        for numero, linea in enumerate(f, 1):
            m = PATRON_ESPERA.search(linea)
            if m:
                cuenta[(m.group(1), numero)] += int(m.group(2) or 1)
    return cuenta


def ejecutar(ruta):
    entorno = dict(os.environ, PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, MAIN, ruta, "--breve", "-o", SALIDA],
                       capture_output=True, text=True, encoding="utf-8", env=entorno)
    encontrados = Counter((fase, int(linea)) for fase, linea in PATRON_ERROR.findall(r.stdout))
    return r.returncode, encontrados, r.stdout + r.stderr


def main():
    detallado = "-v" in sys.argv
    resultados = []
    for grupo in ("valid", "invalid"):
        carpeta = os.path.join(RAIZ, "tests", grupo)
        for nombre in sorted(os.listdir(carpeta)):
            if not nombre.endswith(".sql"):
                continue
            ruta = os.path.join(carpeta, nombre)
            codigo, encontrados, salida = ejecutar(ruta)
            esperado = esperados(ruta)
            if grupo == "valid":
                ok = codigo == 0 and not encontrados
                detalle = "compila y se ejecuta sin errores" if ok else f"código {codigo}, {sum(encontrados.values())} error(es)"
            else:
                faltan = esperado - encontrados
                sobran = encontrados - esperado
                ok = not faltan and not sobran and "Traceback" not in salida
                fases = sorted({f for f, _ in esperado})
                detalle = f"{sum(encontrados.values())}/{sum(esperado.values())} errores esperados ({', '.join(fases)})"
                if faltan:
                    detalle += f"; faltan: {sorted(faltan.elements())}"
                if sobran:
                    detalle += f"; no esperados: {sorted(sobran.elements())}"
            if "Traceback" in salida:
                ok, detalle = False, "el compilador lanzó una excepción de Python"
            resultados.append((grupo, nombre, ok, detalle))
            if detallado:
                print(f"\n--- {grupo}/{nombre} ---")
                for linea in salida.splitlines():
                    if PATRON_ERROR.search(linea) or "Traceback" in linea:
                        print("   " + linea.strip())

    print("\n" + "=" * 96)
    print(f"  {'GRUPO':8} {'ARCHIVO':34} {'RESULTADO':9} DETALLE")
    print("=" * 96)
    for grupo, nombre, ok, detalle in resultados:
        print(f"  {grupo:8} {nombre:34} {'PASA' if ok else 'FALLA':9} {detalle}")
    pasan = sum(1 for r in resultados if r[2])
    print("=" * 96)
    print(f"  {pasan} de {len(resultados)} pruebas pasan.")
    return 0 if pasan == len(resultados) else 1


if __name__ == "__main__":
    sys.exit(main())
