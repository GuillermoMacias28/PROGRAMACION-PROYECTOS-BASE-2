"""
Código Python generado automáticamente por el transpilador SQL -> Python
Archivo fuente: 06_errores_ejecucion.sql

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
    """CREATE TABLE cuentas (id INT PRIMARY KEY, titular VARCHAR(20) NOT NULL, saldo DECIMAL(10,2) CHECK (saldo >= 0));"""
    def E1(f, ctx=None):
        T1 = rt.col(f, None, 'saldo')
        T2 = 0
        T3 = rt.mayor_igual(T1, T2)
        return T3
    rt.crear_tabla('cuentas', [
        {'nombre': 'id', 'tipo': 'INT', 'pk': True},
        {'nombre': 'titular', 'tipo': 'VARCHAR(20)', 'no_nulo': True},
        {'nombre': 'saldo', 'tipo': 'DECIMAL(10,2)', 'check': E1},
    ])


def sentencia_2():
    """CREATE TABLE pagos (folio INT PRIMARY KEY, cuenta INT REFERENCES cuentas(id), monto DECIMAL(10,2));"""
    rt.crear_tabla('pagos', [
        {'nombre': 'folio', 'tipo': 'INT', 'pk': True},
        {'nombre': 'cuenta', 'tipo': 'INT', 'referencia': ('cuentas', 'id')},
        {'nombre': 'monto', 'tipo': 'DECIMAL(10,2)'},
    ])


def sentencia_3():
    """DECLARE divisor INT = 0;"""
    def E2(f, ctx=None):
        T4 = 0
        return T4
    rt.declarar('divisor', 'INT', E2({}))


def sentencia_4():
    """INSERT INTO cuentas VALUES (1, 'Ana', 500), (2, 'Luis', 0);"""
    def E3(f, ctx=None):
        T5 = 1
        return T5
    def E4(f, ctx=None):
        T6 = 'Ana'
        return T6
    def E5(f, ctx=None):
        T7 = 500
        return T7
    rt.insertar('cuentas', None, [E3({}), E4({}), E5({})])
    def E6(f, ctx=None):
        T8 = 2
        return T8
    def E7(f, ctx=None):
        T9 = 'Luis'
        return T9
    def E8(f, ctx=None):
        T10 = 0
        return T10
    rt.insertar('cuentas', None, [E6({}), E7({}), E8({})])


def sentencia_5():
    """SELECT saldo / divisor AS division FROM cuentas;"""
    R1 = rt.escanear('cuentas', 'cuentas')
    def E9(f, ctx=None):
        T11 = rt.col(f, None, 'saldo')
        T12 = rt.col(f, None, 'divisor')
        T13 = rt.div(T11, T12)
        return T13
    R2 = rt.proyectar(R1, [('division', E9)])
    rt.mostrar(R2)


def sentencia_6():
    """INSERT INTO cuentas VALUES (1, 'Repetido', 10);"""
    def E10(f, ctx=None):
        T14 = 1
        return T14
    def E11(f, ctx=None):
        T15 = 'Repetido'
        return T15
    def E12(f, ctx=None):
        T16 = 10
        return T16
    rt.insertar('cuentas', None, [E10({}), E11({}), E12({})])


def sentencia_7():
    """INSERT INTO pagos VALUES (100, 99, 50);"""
    def E13(f, ctx=None):
        T17 = 100
        return T17
    def E14(f, ctx=None):
        T18 = 99
        return T18
    def E15(f, ctx=None):
        T19 = 50
        return T19
    rt.insertar('pagos', None, [E13({}), E14({}), E15({})])


def sentencia_8():
    """UPDATE cuentas SET saldo = saldo - 600 WHERE id = 1;"""
    def E16(f, ctx=None):
        T20 = rt.col(f, None, 'saldo')
        T21 = 600
        T22 = rt.resta(T20, T21)
        return T22
    def E17(f, ctx=None):
        T23 = rt.col(f, None, 'id')
        T24 = 1
        T25 = rt.igual(T23, T24)
        return T25
    rt.actualizar('cuentas', [('saldo', E16)], E17)


def sentencia_9():
    """SELECT (SELECT titular FROM cuentas) AS unico;"""
    R3 = [{}]
    def S1(exterior):   # subconsulta
        with rt.fila_exterior(exterior):
            R4 = rt.escanear('cuentas', 'cuentas')
            def E19(f, ctx=None):
                T26 = rt.col(f, None, 'titular')
                return T26
            R5 = rt.proyectar(R4, [('titular', E19)])
            return R5
    def E18(f, ctx=None):
        T27 = rt.escalar(S1(f))
        return T27
    R6 = rt.proyectar(R3, [('unico', E18)])
    rt.mostrar(R6)


def sentencia_10():
    """SELECT id, titular, saldo FROM cuentas ORDER BY id;"""
    R7 = rt.escanear('cuentas', 'cuentas')
    def E20(f, ctx=None):
        T28 = rt.col(f, None, 'id')
        return T28
    def E21(f, ctx=None):
        T29 = rt.col(f, None, 'titular')
        return T29
    def E22(f, ctx=None):
        T30 = rt.col(f, None, 'saldo')
        return T30
    R8 = rt.proyectar(R7, [('id', E20), ('titular', E21), ('saldo', E22)])
    def E23(f, ctx=None):
        T31 = rt.col(f, None, 'id')
        return T31
    R9 = rt.ordenar(R8, [(E23, False, None)])
    rt.mostrar(R9)

SENTENCIAS = [
    (1, 7, 'CREATE TABLE cuentas (id INT PRIMARY KEY, titular VARCHAR(20) NOT N...', sentencia_1),
    (2, 8, 'CREATE TABLE pagos (folio INT PRIMARY KEY, cuenta INT REFERENCES cu...', sentencia_2),
    (3, 9, 'DECLARE divisor INT = 0;', sentencia_3),
    (4, 11, "INSERT INTO cuentas VALUES (1, 'Ana', 500), (2, 'Luis', 0);", sentencia_4),
    (5, 12, 'SELECT saldo / divisor AS division FROM cuentas;', sentencia_5),
    (6, 13, "INSERT INTO cuentas VALUES (1, 'Repetido', 10);", sentencia_6),
    (7, 14, 'INSERT INTO pagos VALUES (100, 99, 50);', sentencia_7),
    (8, 15, 'UPDATE cuentas SET saldo = saldo - 600 WHERE id = 1;', sentencia_8),
    (9, 16, 'SELECT (SELECT titular FROM cuentas) AS unico;', sentencia_9),
    (10, 17, 'SELECT id, titular, saldo FROM cuentas ORDER BY id;', sentencia_10),
]


if __name__ == "__main__":
    rt.ejecutar(SENTENCIAS)
