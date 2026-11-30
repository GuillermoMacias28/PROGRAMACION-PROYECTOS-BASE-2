"""
Código Python generado automáticamente por el transpilador SQL -> Python
Archivo fuente: hola_mundo.sql

Cada sentencia SQL se tradujo a una función sentencia_N().
R# = relaciones temporales, E# = bloques de expresión, S# = subconsultas, T# = temporales.
Requiere sql_runtime.py (carpeta src/ del proyecto).
"""

import os
import sys

# sql_runtime.py está en la carpeta src/ del proyecto
sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../src')))

import sql_runtime as rt  # noqa: E402



def sentencia_1():
    """SELECT 'Hola, mundo' AS saludo, 2 + 3 * 4 AS aritmetica, (2 + 3) * 4 AS con_parentesis, UPPER('sqlexer') AS nombre, LENGTH('transpilador') AS letras, 10 / 4 AS division_entera, 10 / 4.0 AS division_decimal, CASE WHEN 7 % 2 = 0 THEN 'par' ELSE 'impar' END AS siete_es;"""
    R1 = [{}]
    def E1(f, ctx=None):
        T1 = 'Hola, mundo'
        return T1
    def E2(f, ctx=None):
        T2 = 2
        T3 = 3
        T4 = 4
        T5 = rt.mult(T3, T4)
        T6 = rt.suma(T2, T5)
        return T6
    def E3(f, ctx=None):
        T7 = 2
        T8 = 3
        T9 = rt.suma(T7, T8)
        T10 = 4
        T11 = rt.mult(T9, T10)
        return T11
    def E4(f, ctx=None):
        T12 = 'sqlexer'
        T13 = rt.llamar('UPPER', [T12])
        return T13
    def E5(f, ctx=None):
        T14 = 'transpilador'
        T15 = rt.llamar('LENGTH', [T14])
        return T15
    def E6(f, ctx=None):
        T16 = 10
        T17 = 4
        T18 = rt.div(T16, T17)
        return T18
    def E7(f, ctx=None):
        T19 = 10
        T20 = 4.0
        T21 = rt.div(T19, T20)
        return T21
    def E8(f, ctx=None):
        T23 = 7
        T24 = 2
        T25 = rt.modulo(T23, T24)
        T26 = 0
        T27 = rt.igual(T25, T26)
        if T27 is True:
            T28 = 'par'
            T22 = T28
        else:
            T29 = 'impar'
            T22 = T29
        return T22
    R2 = rt.proyectar(R1, [('saludo', E1), ('aritmetica', E2), ('con_parentesis', E3), ('nombre', E4), ('letras', E5), ('division_entera', E6), ('division_decimal', E7), ('siete_es', E8)])
    rt.mostrar(R2)

SENTENCIAS = [
    (1, 2, "SELECT 'Hola, mundo' AS saludo, 2 + 3 * 4 AS aritmetica, (2 + 3) * ...", sentencia_1),
]


if __name__ == "__main__":
    rt.ejecutar(SENTENCIAS)
