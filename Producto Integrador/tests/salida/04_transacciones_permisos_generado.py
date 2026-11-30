"""
Código Python generado automáticamente por el transpilador SQL -> Python
Archivo fuente: 04_transacciones_permisos.sql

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
    """CREATE TABLE cuentas ( id INT PRIMARY KEY, titular VARCHAR(30) NOT NULL, saldo DECIMAL(12,2) CHECK (saldo >= 0) );"""
    def E1(f, ctx=None):
        T1 = rt.col(f, None, 'saldo')
        T2 = 0
        T3 = rt.mayor_igual(T1, T2)
        return T3
    rt.crear_tabla('cuentas', [
        {'nombre': 'id', 'tipo': 'INT', 'pk': True},
        {'nombre': 'titular', 'tipo': 'VARCHAR(30)', 'no_nulo': True},
        {'nombre': 'saldo', 'tipo': 'DECIMAL(12,2)', 'check': E1},
    ])


def sentencia_2():
    """CREATE TABLE movimientos ( n INT AUTO_INCREMENT PRIMARY KEY, descripcion VARCHAR(40) );"""
    rt.crear_tabla('movimientos', [
        {'nombre': 'n', 'tipo': 'INT', 'pk': True, 'auto': True},
        {'nombre': 'descripcion', 'tipo': 'VARCHAR(40)'},
    ])


def sentencia_3():
    """CREATE TRIGGER registrar ON cuentas BEGIN INSERT INTO movimientos (descripcion) VALUES ('cambio en cuentas'); END;"""
    def P1(*args):   # registrar
        with rt.alcance_local([], args):
            def E2(f, ctx=None):
                T4 = 'cambio en cuentas'
                return T4
            rt.insertar('movimientos', ['descripcion'], [E2({})])
    rt.crear_trigger('registrar', 'cuentas', P1)


def sentencia_4():
    """INSERT INTO cuentas VALUES (1, 'Ana', 1000), (2, 'Luis', 500), (3, 'Marta', 250);"""
    def E3(f, ctx=None):
        T5 = 1
        return T5
    def E4(f, ctx=None):
        T6 = 'Ana'
        return T6
    def E5(f, ctx=None):
        T7 = 1000
        return T7
    rt.insertar('cuentas', None, [E3({}), E4({}), E5({})])
    def E6(f, ctx=None):
        T8 = 2
        return T8
    def E7(f, ctx=None):
        T9 = 'Luis'
        return T9
    def E8(f, ctx=None):
        T10 = 500
        return T10
    rt.insertar('cuentas', None, [E6({}), E7({}), E8({})])
    def E9(f, ctx=None):
        T11 = 3
        return T11
    def E10(f, ctx=None):
        T12 = 'Marta'
        return T12
    def E11(f, ctx=None):
        T13 = 250
        return T13
    rt.insertar('cuentas', None, [E9({}), E10({}), E11({})])


def sentencia_5():
    """CREATE VIEW saldos_altos AS SELECT titular, saldo FROM cuentas WHERE saldo >= 500;"""
    def V1():   # vista saldos_altos
        R1 = rt.escanear('cuentas', 'cuentas')
        def E12(f, ctx=None):
            T14 = rt.col(f, None, 'saldo')
            T15 = 500
            T16 = rt.mayor_igual(T14, T15)
            return T16
        R2 = rt.filtrar(R1, E12)
        def E13(f, ctx=None):
            T17 = rt.col(f, None, 'titular')
            return T17
        def E14(f, ctx=None):
            T18 = rt.col(f, None, 'saldo')
            return T18
        R3 = rt.proyectar(R2, [('titular', E13), ('saldo', E14)])
        return R3
    rt.crear_vista('saldos_altos', V1)


def sentencia_6():
    """SELECT * FROM saldos_altos;"""
    R4 = rt.escanear('saldos_altos', 'saldos_altos')
    R5 = rt.proyectar(R4, [('*', None)])
    rt.mostrar(R5)


def sentencia_7():
    """GRANT SELECT, UPDATE ON cuentas TO cajero;"""
    rt.otorgar(['SELECT', 'UPDATE'], 'cuentas', ['cajero'])


def sentencia_8():
    """GRANT ALL ON movimientos TO auditor, gerente;"""
    rt.otorgar(['ALL'], 'movimientos', ['auditor', 'gerente'])


def sentencia_9():
    """REVOKE UPDATE ON cuentas FROM cajero;"""
    rt.revocar(['UPDATE'], 'cuentas', ['cajero'])


def sentencia_10():
    """DENY DELETE ON cuentas TO cajero;"""
    rt.denegar(['DELETE'], 'cuentas', ['cajero'])


def sentencia_11():
    """BEGIN TRANSACTION;"""
    rt.iniciar_transaccion(None)


def sentencia_12():
    """UPDATE cuentas SET saldo = saldo - 200 WHERE id = 1;"""
    def E15(f, ctx=None):
        T19 = rt.col(f, None, 'saldo')
        T20 = 200
        T21 = rt.resta(T19, T20)
        return T21
    def E16(f, ctx=None):
        T22 = rt.col(f, None, 'id')
        T23 = 1
        T24 = rt.igual(T22, T23)
        return T24
    rt.actualizar('cuentas', [('saldo', E15)], E16)


def sentencia_13():
    """UPDATE cuentas SET saldo = saldo + 200 WHERE id = 2;"""
    def E17(f, ctx=None):
        T25 = rt.col(f, None, 'saldo')
        T26 = 200
        T27 = rt.suma(T25, T26)
        return T27
    def E18(f, ctx=None):
        T28 = rt.col(f, None, 'id')
        T29 = 2
        T30 = rt.igual(T28, T29)
        return T30
    rt.actualizar('cuentas', [('saldo', E17)], E18)


def sentencia_14():
    """SAVEPOINT transferencia;"""
    rt.punto_guardado('transferencia')


def sentencia_15():
    """DELETE FROM cuentas WHERE id = 3;"""
    def E19(f, ctx=None):
        T31 = rt.col(f, None, 'id')
        T32 = 3
        T33 = rt.igual(T31, T32)
        return T33
    rt.eliminar('cuentas', E19)


def sentencia_16():
    """SELECT id, titular, saldo FROM cuentas ORDER BY id;"""
    R6 = rt.escanear('cuentas', 'cuentas')
    def E20(f, ctx=None):
        T34 = rt.col(f, None, 'id')
        return T34
    def E21(f, ctx=None):
        T35 = rt.col(f, None, 'titular')
        return T35
    def E22(f, ctx=None):
        T36 = rt.col(f, None, 'saldo')
        return T36
    R7 = rt.proyectar(R6, [('id', E20), ('titular', E21), ('saldo', E22)])
    def E23(f, ctx=None):
        T37 = rt.col(f, None, 'id')
        return T37
    R8 = rt.ordenar(R7, [(E23, False, None)])
    rt.mostrar(R8)


def sentencia_17():
    """ROLLBACK TO SAVEPOINT transferencia;"""
    rt.revertir('transferencia')


def sentencia_18():
    """SELECT id, titular, saldo FROM cuentas ORDER BY id;"""
    R9 = rt.escanear('cuentas', 'cuentas')
    def E24(f, ctx=None):
        T38 = rt.col(f, None, 'id')
        return T38
    def E25(f, ctx=None):
        T39 = rt.col(f, None, 'titular')
        return T39
    def E26(f, ctx=None):
        T40 = rt.col(f, None, 'saldo')
        return T40
    R10 = rt.proyectar(R9, [('id', E24), ('titular', E25), ('saldo', E26)])
    def E27(f, ctx=None):
        T41 = rt.col(f, None, 'id')
        return T41
    R11 = rt.ordenar(R10, [(E27, False, None)])
    rt.mostrar(R11)


def sentencia_19():
    """COMMIT;"""
    rt.confirmar()


def sentencia_20():
    """BEGIN TRANSACTION;"""
    rt.iniciar_transaccion(None)


def sentencia_21():
    """CREATE TABLE temporal (x INT);"""
    rt.crear_tabla('temporal', [
        {'nombre': 'x', 'tipo': 'INT'},
    ])


def sentencia_22():
    """UPDATE cuentas SET saldo = 0;"""
    def E28(f, ctx=None):
        T42 = 0
        return T42
    rt.actualizar('cuentas', [('saldo', E28)], None)


def sentencia_23():
    """DROP TABLE movimientos;"""
    rt.eliminar_objeto('TABLE', 'movimientos', None)


def sentencia_24():
    """ROLLBACK;"""
    rt.revertir(None)


def sentencia_25():
    """SELECT id, titular, saldo FROM cuentas ORDER BY id;"""
    R12 = rt.escanear('cuentas', 'cuentas')
    def E29(f, ctx=None):
        T43 = rt.col(f, None, 'id')
        return T43
    def E30(f, ctx=None):
        T44 = rt.col(f, None, 'titular')
        return T44
    def E31(f, ctx=None):
        T45 = rt.col(f, None, 'saldo')
        return T45
    R13 = rt.proyectar(R12, [('id', E29), ('titular', E30), ('saldo', E31)])
    def E32(f, ctx=None):
        T46 = rt.col(f, None, 'id')
        return T46
    R14 = rt.ordenar(R13, [(E32, False, None)])
    rt.mostrar(R14)


def sentencia_26():
    """SELECT COUNT(*) AS movimientos_registrados FROM movimientos;"""
    R15 = rt.escanear('movimientos', 'movimientos')
    R16 = rt.agrupar(R15, [])
    def E33(f, ctx=None):
        T47 = rt.agregar('COUNT', rt.grupo(f), contar_todo=True)
        return T47
    R17 = rt.proyectar(R16, [('movimientos_registrados', E33)])
    rt.mostrar(R17)


def sentencia_27():
    """SELECT * FROM saldos_altos;"""
    R18 = rt.escanear('saldos_altos', 'saldos_altos')
    R19 = rt.proyectar(R18, [('*', None)])
    rt.mostrar(R19)

SENTENCIAS = [
    (1, 5, 'CREATE TABLE cuentas ( id INT PRIMARY KEY, titular VARCHAR(30) NOT ...', sentencia_1),
    (2, 11, 'CREATE TABLE movimientos ( n INT AUTO_INCREMENT PRIMARY KEY, descri...', sentencia_2),
    (3, 17, 'CREATE TRIGGER registrar ON cuentas BEGIN INSERT INTO movimientos (...', sentencia_3),
    (4, 21, "INSERT INTO cuentas VALUES (1, 'Ana', 1000), (2, 'Luis', 500), (3, ...", sentencia_4),
    (5, 23, 'CREATE VIEW saldos_altos AS SELECT titular, saldo FROM cuentas WHER...', sentencia_5),
    (6, 24, 'SELECT * FROM saldos_altos;', sentencia_6),
    (7, 27, 'GRANT SELECT, UPDATE ON cuentas TO cajero;', sentencia_7),
    (8, 28, 'GRANT ALL ON movimientos TO auditor, gerente;', sentencia_8),
    (9, 29, 'REVOKE UPDATE ON cuentas FROM cajero;', sentencia_9),
    (10, 30, 'DENY DELETE ON cuentas TO cajero;', sentencia_10),
    (11, 33, 'BEGIN TRANSACTION;', sentencia_11),
    (12, 34, 'UPDATE cuentas SET saldo = saldo - 200 WHERE id = 1;', sentencia_12),
    (13, 35, 'UPDATE cuentas SET saldo = saldo + 200 WHERE id = 2;', sentencia_13),
    (14, 36, 'SAVEPOINT transferencia;', sentencia_14),
    (15, 37, 'DELETE FROM cuentas WHERE id = 3;', sentencia_15),
    (16, 38, 'SELECT id, titular, saldo FROM cuentas ORDER BY id;', sentencia_16),
    (17, 39, 'ROLLBACK TO SAVEPOINT transferencia;', sentencia_17),
    (18, 40, 'SELECT id, titular, saldo FROM cuentas ORDER BY id;', sentencia_18),
    (19, 41, 'COMMIT;', sentencia_19),
    (20, 44, 'BEGIN TRANSACTION;', sentencia_20),
    (21, 45, 'CREATE TABLE temporal (x INT);', sentencia_21),
    (22, 46, 'UPDATE cuentas SET saldo = 0;', sentencia_22),
    (23, 47, 'DROP TABLE movimientos;', sentencia_23),
    (24, 48, 'ROLLBACK;', sentencia_24),
    (25, 50, 'SELECT id, titular, saldo FROM cuentas ORDER BY id;', sentencia_25),
    (26, 51, 'SELECT COUNT(*) AS movimientos_registrados FROM movimientos;', sentencia_26),
    (27, 52, 'SELECT * FROM saldos_altos;', sentencia_27),
]


if __name__ == "__main__":
    rt.ejecutar(SENTENCIAS)
