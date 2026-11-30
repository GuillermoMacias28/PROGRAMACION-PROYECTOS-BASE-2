"""
Código Python generado automáticamente por el transpilador SQL -> Python
Archivo fuente: calificaciones.sql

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
    """CREATE TABLE calificaciones (alumno VARCHAR(30) NOT NULL, materia VARCHAR(30) NOT NULL, calificacion INT);"""
    rt.crear_tabla('calificaciones', [
        {'nombre': 'alumno', 'tipo': 'VARCHAR(30)', 'no_nulo': True},
        {'nombre': 'materia', 'tipo': 'VARCHAR(30)', 'no_nulo': True},
        {'nombre': 'calificacion', 'tipo': 'INT'},
    ])


def sentencia_2():
    """INSERT INTO calificaciones VALUES ('Andrea', 'Programación de Sistemas', 95), ('Andrea', 'Redes', 88), ('Bruno', 'Programación de Sistemas', 64), ('Bruno', 'Redes', 71), ('Carla', 'Programación de Sistemas', 82), ('Carla', 'Redes', 59);"""
    def E1(f, ctx=None):
        T1 = 'Andrea'
        return T1
    def E2(f, ctx=None):
        T2 = 'Programación de Sistemas'
        return T2
    def E3(f, ctx=None):
        T3 = 95
        return T3
    rt.insertar('calificaciones', None, [E1({}), E2({}), E3({})])
    def E4(f, ctx=None):
        T4 = 'Andrea'
        return T4
    def E5(f, ctx=None):
        T5 = 'Redes'
        return T5
    def E6(f, ctx=None):
        T6 = 88
        return T6
    rt.insertar('calificaciones', None, [E4({}), E5({}), E6({})])
    def E7(f, ctx=None):
        T7 = 'Bruno'
        return T7
    def E8(f, ctx=None):
        T8 = 'Programación de Sistemas'
        return T8
    def E9(f, ctx=None):
        T9 = 64
        return T9
    rt.insertar('calificaciones', None, [E7({}), E8({}), E9({})])
    def E10(f, ctx=None):
        T10 = 'Bruno'
        return T10
    def E11(f, ctx=None):
        T11 = 'Redes'
        return T11
    def E12(f, ctx=None):
        T12 = 71
        return T12
    rt.insertar('calificaciones', None, [E10({}), E11({}), E12({})])
    def E13(f, ctx=None):
        T13 = 'Carla'
        return T13
    def E14(f, ctx=None):
        T14 = 'Programación de Sistemas'
        return T14
    def E15(f, ctx=None):
        T15 = 82
        return T15
    rt.insertar('calificaciones', None, [E13({}), E14({}), E15({})])
    def E16(f, ctx=None):
        T16 = 'Carla'
        return T16
    def E17(f, ctx=None):
        T17 = 'Redes'
        return T17
    def E18(f, ctx=None):
        T18 = 59
        return T18
    rt.insertar('calificaciones', None, [E16({}), E17({}), E18({})])


def sentencia_3():
    """CREATE FUNCTION situacion(promedio DECIMAL(5,2)) VARCHAR(20) BEGIN SELECT CASE WHEN promedio >= 90 THEN 'excelente' WHEN promedio >= 70 THEN 'aprobado' ELSE 'en riesgo' END; END;"""
    def P1(*args):   # situacion
        with rt.alcance_local(['promedio'], args):
            R1 = [{}]
            def E19(f, ctx=None):
                T20 = rt.col(f, None, 'promedio')
                T21 = 90
                T22 = rt.mayor_igual(T20, T21)
                if T22 is True:
                    T23 = 'excelente'
                    T19 = T23
                else:
                    T24 = rt.col(f, None, 'promedio')
                    T25 = 70
                    T26 = rt.mayor_igual(T24, T25)
                    if T26 is True:
                        T27 = 'aprobado'
                        T19 = T27
                    else:
                        T28 = 'en riesgo'
                        T19 = T28
                return T19
            R2 = rt.proyectar(R1, [('case', E19)])
            return rt.escalar(R2)
    rt.crear_procedimiento('situacion', P1, 'FUNCTION')


def sentencia_4():
    """SELECT alumno, ROUND(AVG(calificacion), 1) AS promedio, situacion(AVG(calificacion)) AS situacion, MIN(calificacion) AS peor, MAX(calificacion) AS mejor FROM calificaciones GROUP BY alumno ORDER BY promedio DESC;"""
    R3 = rt.escanear('calificaciones', 'calificaciones')
    def E20(f, ctx=None):
        T29 = rt.col(f, None, 'alumno')
        return T29
    R4 = rt.agrupar(R3, [E20])
    def E21(f, ctx=None):
        T30 = rt.col(f, None, 'alumno')
        return T30
    def E23(f, ctx=None):
        T31 = rt.col(f, None, 'calificacion')
        return T31
    def E22(f, ctx=None):
        T32 = rt.agregar('AVG', [E23(x, ctx) for x in rt.grupo(f)])
        T33 = 1
        T34 = rt.llamar('ROUND', [T32, T33])
        return T34
    def E25(f, ctx=None):
        T35 = rt.col(f, None, 'calificacion')
        return T35
    def E24(f, ctx=None):
        T36 = rt.agregar('AVG', [E25(x, ctx) for x in rt.grupo(f)])
        T37 = rt.llamar('SITUACION', [T36])
        return T37
    def E27(f, ctx=None):
        T38 = rt.col(f, None, 'calificacion')
        return T38
    def E26(f, ctx=None):
        T39 = rt.agregar('MIN', [E27(x, ctx) for x in rt.grupo(f)])
        return T39
    def E29(f, ctx=None):
        T40 = rt.col(f, None, 'calificacion')
        return T40
    def E28(f, ctx=None):
        T41 = rt.agregar('MAX', [E29(x, ctx) for x in rt.grupo(f)])
        return T41
    R5 = rt.proyectar(R4, [('alumno', E21), ('promedio', E22), ('situacion', E24), ('peor', E26), ('mejor', E28)])
    def E30(f, ctx=None):
        T42 = rt.col(f, None, 'promedio')
        return T42
    R6 = rt.ordenar(R5, [(E30, True, None)])
    rt.mostrar(R6)


def sentencia_5():
    """SELECT alumno, materia, calificacion FROM calificaciones WHERE calificacion < 70;"""
    R7 = rt.escanear('calificaciones', 'calificaciones')
    def E31(f, ctx=None):
        T43 = rt.col(f, None, 'calificacion')
        T44 = 70
        T45 = rt.menor(T43, T44)
        return T45
    R8 = rt.filtrar(R7, E31)
    def E32(f, ctx=None):
        T46 = rt.col(f, None, 'alumno')
        return T46
    def E33(f, ctx=None):
        T47 = rt.col(f, None, 'materia')
        return T47
    def E34(f, ctx=None):
        T48 = rt.col(f, None, 'calificacion')
        return T48
    R9 = rt.proyectar(R8, [('alumno', E32), ('materia', E33), ('calificacion', E34)])
    rt.mostrar(R9)

SENTENCIAS = [
    (1, 2, 'CREATE TABLE calificaciones (alumno VARCHAR(30) NOT NULL, materia V...', sentencia_1),
    (2, 4, "INSERT INTO calificaciones VALUES ('Andrea', 'Programación de Siste...", sentencia_2),
    (3, 9, 'CREATE FUNCTION situacion(promedio DECIMAL(5,2)) VARCHAR(20) BEGIN ...', sentencia_3),
    (4, 15, 'SELECT alumno, ROUND(AVG(calificacion), 1) AS promedio, situacion(A...', sentencia_4),
    (5, 19, 'SELECT alumno, materia, calificacion FROM calificaciones WHERE cali...', sentencia_5),
]


if __name__ == "__main__":
    rt.ejecutar(SENTENCIAS)
