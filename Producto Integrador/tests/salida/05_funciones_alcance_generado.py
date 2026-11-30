"""
Código Python generado automáticamente por el transpilador SQL -> Python
Archivo fuente: 05_funciones_alcance.sql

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
    """DECLARE n INT = 100;"""
    def E1(f, ctx=None):
        T1 = 100
        return T1
    rt.declarar('n', 'INT', E1({}))


def sentencia_2():
    """DECLARE mensaje VARCHAR(30) = 'variable global';"""
    def E2(f, ctx=None):
        T2 = 'variable global'
        return T2
    rt.declarar('mensaje', 'VARCHAR(30)', E2({}))


def sentencia_3():
    """CREATE FUNCTION fibonacci(n INT) INT BEGIN SELECT CASE WHEN n <= 1 THEN n ELSE fibonacci(n - 1) + fibonacci(n - 2) END; END;"""
    def P1(*args):   # fibonacci
        with rt.alcance_local(['n'], args):
            R1 = [{}]
            def E3(f, ctx=None):
                T4 = rt.col(f, None, 'n')
                T5 = 1
                T6 = rt.menor_igual(T4, T5)
                if T6 is True:
                    T7 = rt.col(f, None, 'n')
                    T3 = T7
                else:
                    T8 = rt.col(f, None, 'n')
                    T9 = 1
                    T10 = rt.resta(T8, T9)
                    T11 = rt.llamar('FIBONACCI', [T10])
                    T12 = rt.col(f, None, 'n')
                    T13 = 2
                    T14 = rt.resta(T12, T13)
                    T15 = rt.llamar('FIBONACCI', [T14])
                    T16 = rt.suma(T11, T15)
                    T3 = T16
                return T3
            R2 = rt.proyectar(R1, [('case', E3)])
            return rt.escalar(R2)
    rt.crear_procedimiento('fibonacci', P1, 'FUNCTION')


def sentencia_4():
    """CREATE FUNCTION potencia(base INT, exponente INT) INT BEGIN SELECT CASE WHEN exponente = 0 THEN 1 ELSE base * potencia(base, exponente - 1) END; END;"""
    def P2(*args):   # potencia
        with rt.alcance_local(['base', 'exponente'], args):
            R3 = [{}]
            def E4(f, ctx=None):
                T18 = rt.col(f, None, 'exponente')
                T19 = 0
                T20 = rt.igual(T18, T19)
                if T20 is True:
                    T21 = 1
                    T17 = T21
                else:
                    T22 = rt.col(f, None, 'base')
                    T23 = rt.col(f, None, 'base')
                    T24 = rt.col(f, None, 'exponente')
                    T25 = 1
                    T26 = rt.resta(T24, T25)
                    T27 = rt.llamar('POTENCIA', [T23, T26])
                    T28 = rt.mult(T22, T27)
                    T17 = T28
                return T17
            R4 = rt.proyectar(R3, [('case', E4)])
            return rt.escalar(R4)
    rt.crear_procedimiento('potencia', P2, 'FUNCTION')


def sentencia_5():
    """CREATE FUNCTION describir(valor INT) VARCHAR(40) BEGIN DECLARE mensaje VARCHAR(30) = 'local'; SELECT CASE WHEN valor < 0 THEN 'negativo' WHEN valor = 0 THEN 'cero' ELSE CASE WHEN valor % 2 = 0 THEN 'par, ' || mensaje ELSE 'impar, ' || mensaje END END; END;"""
    def P3(*args):   # describir
        with rt.alcance_local(['valor'], args):
            def E5(f, ctx=None):
                T29 = 'local'
                return T29
            rt.declarar('mensaje', 'VARCHAR(30)', E5({}))
            R5 = [{}]
            def E6(f, ctx=None):
                T31 = rt.col(f, None, 'valor')
                T32 = 0
                T33 = rt.menor(T31, T32)
                if T33 is True:
                    T34 = 'negativo'
                    T30 = T34
                else:
                    T35 = rt.col(f, None, 'valor')
                    T36 = 0
                    T37 = rt.igual(T35, T36)
                    if T37 is True:
                        T38 = 'cero'
                        T30 = T38
                    else:
                        T40 = rt.col(f, None, 'valor')
                        T41 = 2
                        T42 = rt.modulo(T40, T41)
                        T43 = 0
                        T44 = rt.igual(T42, T43)
                        if T44 is True:
                            T45 = 'par, '
                            T46 = rt.col(f, None, 'mensaje')
                            T47 = rt.concat(T45, T46)
                            T39 = T47
                        else:
                            T48 = 'impar, '
                            T49 = rt.col(f, None, 'mensaje')
                            T50 = rt.concat(T48, T49)
                            T39 = T50
                        T30 = T39
                return T30
            R6 = rt.proyectar(R5, [('case', E6)])
            return rt.escalar(R6)
    rt.crear_procedimiento('describir', P3, 'FUNCTION')


def sentencia_6():
    """CREATE FUNCTION promedio3(a DECIMAL(8,2), b DECIMAL(8,2), c DECIMAL(8,2)) DECIMAL(8,2) BEGIN SELECT ROUND((a + b + c) / 3, 2); END;"""
    def P4(*args):   # promedio3
        with rt.alcance_local(['a', 'b', 'c'], args):
            R7 = [{}]
            def E7(f, ctx=None):
                T51 = rt.col(f, None, 'a')
                T52 = rt.col(f, None, 'b')
                T53 = rt.suma(T51, T52)
                T54 = rt.col(f, None, 'c')
                T55 = rt.suma(T53, T54)
                T56 = 3
                T57 = rt.div(T55, T56)
                T58 = 2
                T59 = rt.llamar('ROUND', [T57, T58])
                return T59
            R8 = rt.proyectar(R7, [('round', E7)])
            return rt.escalar(R8)
    rt.crear_procedimiento('promedio3', P4, 'FUNCTION')


def sentencia_7():
    """SELECT fibonacci(10) AS fib_10, potencia(2, 10) AS dos_a_la_10, promedio3(7, 8.5, 10) AS promedio;"""
    R9 = [{}]
    def E8(f, ctx=None):
        T60 = 10
        T61 = rt.llamar('FIBONACCI', [T60])
        return T61
    def E9(f, ctx=None):
        T62 = 2
        T63 = 10
        T64 = rt.llamar('POTENCIA', [T62, T63])
        return T64
    def E10(f, ctx=None):
        T65 = 7
        T66 = 8.5
        T67 = 10
        T68 = rt.llamar('PROMEDIO3', [T65, T66, T67])
        return T68
    R10 = rt.proyectar(R9, [('fib_10', E8), ('dos_a_la_10', E9), ('promedio', E10)])
    rt.mostrar(R10)


def sentencia_8():
    """SELECT describir(7) AS siete, describir(8) AS ocho, describir(0) AS cero, describir(-3) AS menos_tres;"""
    R11 = [{}]
    def E11(f, ctx=None):
        T69 = 7
        T70 = rt.llamar('DESCRIBIR', [T69])
        return T70
    def E12(f, ctx=None):
        T71 = 8
        T72 = rt.llamar('DESCRIBIR', [T71])
        return T72
    def E13(f, ctx=None):
        T73 = 0
        T74 = rt.llamar('DESCRIBIR', [T73])
        return T74
    def E14(f, ctx=None):
        T75 = 3
        T76 = rt.neg(T75)
        T77 = rt.llamar('DESCRIBIR', [T76])
        return T77
    R12 = rt.proyectar(R11, [('siete', E11), ('ocho', E12), ('cero', E13), ('menos_tres', E14)])
    rt.mostrar(R12)


def sentencia_9():
    """SELECT n AS n_global, mensaje AS mensaje_global, fibonacci(n - 90) AS fib_de_n_menos_90;"""
    R13 = [{}]
    def E15(f, ctx=None):
        T78 = rt.col(f, None, 'n')
        return T78
    def E16(f, ctx=None):
        T79 = rt.col(f, None, 'mensaje')
        return T79
    def E17(f, ctx=None):
        T80 = rt.col(f, None, 'n')
        T81 = 90
        T82 = rt.resta(T80, T81)
        T83 = rt.llamar('FIBONACCI', [T82])
        return T83
    R14 = rt.proyectar(R13, [('n_global', E15), ('mensaje_global', E16), ('fib_de_n_menos_90', E17)])
    rt.mostrar(R14)


def sentencia_10():
    """SELECT potencia(3, 4) - fibonacci(7) * 2 AS calculo, CASE WHEN fibonacci(12) > potencia(2, 7) THEN 'fib(12) gana' ELSE 'potencia gana' END AS comparacion;"""
    R15 = [{}]
    def E18(f, ctx=None):
        T84 = 3
        T85 = 4
        T86 = rt.llamar('POTENCIA', [T84, T85])
        T87 = 7
        T88 = rt.llamar('FIBONACCI', [T87])
        T89 = 2
        T90 = rt.mult(T88, T89)
        T91 = rt.resta(T86, T90)
        return T91
    def E19(f, ctx=None):
        T93 = 12
        T94 = rt.llamar('FIBONACCI', [T93])
        T95 = 2
        T96 = 7
        T97 = rt.llamar('POTENCIA', [T95, T96])
        T98 = rt.mayor(T94, T97)
        if T98 is True:
            T99 = 'fib(12) gana'
            T92 = T99
        else:
            T100 = 'potencia gana'
            T92 = T100
        return T92
    R16 = rt.proyectar(R15, [('calculo', E18), ('comparacion', E19)])
    rt.mostrar(R16)

SENTENCIAS = [
    (1, 7, 'DECLARE n INT = 100;', sentencia_1),
    (2, 8, "DECLARE mensaje VARCHAR(30) = 'variable global';", sentencia_2),
    (3, 10, 'CREATE FUNCTION fibonacci(n INT) INT BEGIN SELECT CASE WHEN n <= 1 ...', sentencia_3),
    (4, 14, 'CREATE FUNCTION potencia(base INT, exponente INT) INT BEGIN SELECT ...', sentencia_4),
    (5, 18, 'CREATE FUNCTION describir(valor INT) VARCHAR(40) BEGIN DECLARE mens...', sentencia_5),
    (6, 29, 'CREATE FUNCTION promedio3(a DECIMAL(8,2), b DECIMAL(8,2), c DECIMAL...', sentencia_6),
    (7, 33, 'SELECT fibonacci(10) AS fib_10, potencia(2, 10) AS dos_a_la_10, pro...', sentencia_7),
    (8, 34, 'SELECT describir(7) AS siete, describir(8) AS ocho, describir(0) AS...', sentencia_8),
    (9, 37, 'SELECT n AS n_global, mensaje AS mensaje_global, fibonacci(n - 90) ...', sentencia_9),
    (10, 40, 'SELECT potencia(3, 4) - fibonacci(7) * 2 AS calculo, CASE WHEN fibo...', sentencia_10),
]


if __name__ == "__main__":
    rt.ejecutar(SENTENCIAS)
