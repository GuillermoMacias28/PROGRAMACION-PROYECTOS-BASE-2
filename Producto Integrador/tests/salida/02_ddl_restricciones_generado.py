"""
Código Python generado automáticamente por el transpilador SQL -> Python
Archivo fuente: 02_ddl_restricciones.sql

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
    """CREATE DATABASE escuela;"""
    rt.crear_objeto('DATABASE', 'escuela')


def sentencia_2():
    """CREATE SCHEMA academico;"""
    rt.crear_objeto('SCHEMA', 'academico')


def sentencia_3():
    """CREATE TABLE alumnos ( matricula INT PRIMARY KEY, nombre VARCHAR(40) NOT NULL, carrera VARCHAR(10) DEFAULT 'ISC', promedio DECIMAL(4,2) CHECK (promedio >= 0 AND promedio <= 10) );"""
    def E1(f, ctx=None):
        T1 = 'ISC'
        return T1
    def E2(f, ctx=None):
        T2 = rt.col(f, None, 'promedio')
        T3 = 0
        T4 = rt.mayor_igual(T2, T3)
        T5 = rt.col(f, None, 'promedio')
        T6 = 10
        T7 = rt.menor_igual(T5, T6)
        T8 = rt.y(T4, T7)
        return T8
    rt.crear_tabla('alumnos', [
        {'nombre': 'matricula', 'tipo': 'INT', 'pk': True},
        {'nombre': 'nombre', 'tipo': 'VARCHAR(40)', 'no_nulo': True},
        {'nombre': 'carrera', 'tipo': 'VARCHAR(10)', 'default': E1},
        {'nombre': 'promedio', 'tipo': 'DECIMAL(4,2)', 'check': E2},
    ])


def sentencia_4():
    """CREATE TABLE materias ( clave VARCHAR(8) PRIMARY KEY, nombre VARCHAR(40) NOT NULL UNIQUE, creditos INT DEFAULT 5 );"""
    def E3(f, ctx=None):
        T9 = 5
        return T9
    rt.crear_tabla('materias', [
        {'nombre': 'clave', 'tipo': 'VARCHAR(8)', 'pk': True},
        {'nombre': 'nombre', 'tipo': 'VARCHAR(40)', 'no_nulo': True, 'unico': True},
        {'nombre': 'creditos', 'tipo': 'INT', 'default': E3},
    ])


def sentencia_5():
    """CREATE TABLE inscripciones ( id INT AUTO_INCREMENT PRIMARY KEY, matricula INT NOT NULL, clave VARCHAR(8) NOT NULL, calificacion INT, CONSTRAINT fk_alumno FOREIGN KEY (matricula) REFERENCES alumnos (matricula), CONSTRAINT fk_materia FOREIGN KEY (clave) REFERENCES materias (clave), CHECK (calificacion BETWEEN 0 AND 100) );"""
    def E4(f, ctx=None):
        T10 = rt.col(f, None, 'calificacion')
        T11 = 0
        T12 = 100
        T13 = rt.mayor_igual(T10, T11)
        T14 = rt.menor_igual(T10, T12)
        T15 = rt.y(T13, T14)
        return T15
    rt.crear_tabla('inscripciones', [
        {'nombre': 'id', 'tipo': 'INT', 'pk': True, 'auto': True},
        {'nombre': 'matricula', 'tipo': 'INT', 'no_nulo': True},
        {'nombre': 'clave', 'tipo': 'VARCHAR(8)', 'no_nulo': True},
        {'nombre': 'calificacion', 'tipo': 'INT'},
    ], [
        {'tipo': 'FOREIGN KEY', 'nombre': 'fk_alumno', 'columnas': ['matricula'], 'tabla_ref': 'alumnos', 'columnas_ref': ['matricula']},
        {'tipo': 'FOREIGN KEY', 'nombre': 'fk_materia', 'columnas': ['clave'], 'tabla_ref': 'materias', 'columnas_ref': ['clave']},
        {'tipo': 'CHECK', 'columnas': [], 'expresion': E4},
    ])


def sentencia_6():
    """CREATE UNIQUE INDEX idx_inscripcion ON inscripciones (matricula, clave);"""
    rt.crear_indice('idx_inscripcion', 'inscripciones', ['matricula', 'clave'], unico=True)


def sentencia_7():
    """INSERT INTO alumnos (matricula, nombre, promedio) VALUES (1001, 'Andrea Salinas', 9.4), (1002, 'Bruno Castillo', 8.1), (1003, 'Carla Ibarra', 7.6);"""
    def E5(f, ctx=None):
        T16 = 1001
        return T16
    def E6(f, ctx=None):
        T17 = 'Andrea Salinas'
        return T17
    def E7(f, ctx=None):
        T18 = 9.4
        return T18
    rt.insertar('alumnos', ['matricula', 'nombre', 'promedio'], [E5({}), E6({}), E7({})])
    def E8(f, ctx=None):
        T19 = 1002
        return T19
    def E9(f, ctx=None):
        T20 = 'Bruno Castillo'
        return T20
    def E10(f, ctx=None):
        T21 = 8.1
        return T21
    rt.insertar('alumnos', ['matricula', 'nombre', 'promedio'], [E8({}), E9({}), E10({})])
    def E11(f, ctx=None):
        T22 = 1003
        return T22
    def E12(f, ctx=None):
        T23 = 'Carla Ibarra'
        return T23
    def E13(f, ctx=None):
        T24 = 7.6
        return T24
    rt.insertar('alumnos', ['matricula', 'nombre', 'promedio'], [E11({}), E12({}), E13({})])


def sentencia_8():
    """INSERT INTO alumnos VALUES (1004, 'Diego Fuentes', 'IME', 8.8);"""
    def E14(f, ctx=None):
        T25 = 1004
        return T25
    def E15(f, ctx=None):
        T26 = 'Diego Fuentes'
        return T26
    def E16(f, ctx=None):
        T27 = 'IME'
        return T27
    def E17(f, ctx=None):
        T28 = 8.8
        return T28
    rt.insertar('alumnos', None, [E14({}), E15({}), E16({}), E17({})])


def sentencia_9():
    """INSERT INTO materias (clave, nombre, creditos) VALUES ('PSB2', 'Programación de Sistemas de Base 2', 8), ('BD1', 'Bases de Datos', 6);"""
    def E18(f, ctx=None):
        T29 = 'PSB2'
        return T29
    def E19(f, ctx=None):
        T30 = 'Programación de Sistemas de Base 2'
        return T30
    def E20(f, ctx=None):
        T31 = 8
        return T31
    rt.insertar('materias', ['clave', 'nombre', 'creditos'], [E18({}), E19({}), E20({})])
    def E21(f, ctx=None):
        T32 = 'BD1'
        return T32
    def E22(f, ctx=None):
        T33 = 'Bases de Datos'
        return T33
    def E23(f, ctx=None):
        T34 = 6
        return T34
    rt.insertar('materias', ['clave', 'nombre', 'creditos'], [E21({}), E22({}), E23({})])


def sentencia_10():
    """INSERT INTO materias (clave, nombre) VALUES ('RED', 'Redes de Computadoras');"""
    def E24(f, ctx=None):
        T35 = 'RED'
        return T35
    def E25(f, ctx=None):
        T36 = 'Redes de Computadoras'
        return T36
    rt.insertar('materias', ['clave', 'nombre'], [E24({}), E25({})])


def sentencia_11():
    """INSERT INTO inscripciones (matricula, clave, calificacion) VALUES (1001, 'PSB2', 95), (1001, 'BD1', 88), (1002, 'PSB2', 65), (1003, 'RED', 72), (1004, 'PSB2', NULL);"""
    def E26(f, ctx=None):
        T37 = 1001
        return T37
    def E27(f, ctx=None):
        T38 = 'PSB2'
        return T38
    def E28(f, ctx=None):
        T39 = 95
        return T39
    rt.insertar('inscripciones', ['matricula', 'clave', 'calificacion'], [E26({}), E27({}), E28({})])
    def E29(f, ctx=None):
        T40 = 1001
        return T40
    def E30(f, ctx=None):
        T41 = 'BD1'
        return T41
    def E31(f, ctx=None):
        T42 = 88
        return T42
    rt.insertar('inscripciones', ['matricula', 'clave', 'calificacion'], [E29({}), E30({}), E31({})])
    def E32(f, ctx=None):
        T43 = 1002
        return T43
    def E33(f, ctx=None):
        T44 = 'PSB2'
        return T44
    def E34(f, ctx=None):
        T45 = 65
        return T45
    rt.insertar('inscripciones', ['matricula', 'clave', 'calificacion'], [E32({}), E33({}), E34({})])
    def E35(f, ctx=None):
        T46 = 1003
        return T46
    def E36(f, ctx=None):
        T47 = 'RED'
        return T47
    def E37(f, ctx=None):
        T48 = 72
        return T48
    rt.insertar('inscripciones', ['matricula', 'clave', 'calificacion'], [E35({}), E36({}), E37({})])
    def E38(f, ctx=None):
        T49 = 1004
        return T49
    def E39(f, ctx=None):
        T50 = 'PSB2'
        return T50
    def E40(f, ctx=None):
        T51 = None
        return T51
    rt.insertar('inscripciones', ['matricula', 'clave', 'calificacion'], [E38({}), E39({}), E40({})])


def sentencia_12():
    """SELECT * FROM alumnos;"""
    R1 = rt.escanear('alumnos', 'alumnos')
    R2 = rt.proyectar(R1, [('*', None)])
    rt.mostrar(R2)


def sentencia_13():
    """SELECT * FROM inscripciones;"""
    R3 = rt.escanear('inscripciones', 'inscripciones')
    R4 = rt.proyectar(R3, [('*', None)])
    rt.mostrar(R4)


def sentencia_14():
    """ALTER TABLE alumnos ADD COLUMN correo VARCHAR(60);"""
    rt.alterar_agregar_columna('alumnos', {'nombre': 'correo', 'tipo': 'VARCHAR(60)'})


def sentencia_15():
    """ALTER TABLE alumnos RENAME COLUMN carrera TO programa;"""
    rt.alterar_renombrar_columna('alumnos', 'carrera', 'programa')


def sentencia_16():
    """ALTER TABLE materias ALTER COLUMN creditos BIGINT;"""
    rt.alterar_tipo_columna('materias', 'creditos', 'BIGINT')


def sentencia_17():
    """UPDATE alumnos SET correo = LOWER(SUBSTR(nombre, 1, 5)) || '@uat.edu.mx';"""
    def E41(f, ctx=None):
        T52 = rt.col(f, None, 'nombre')
        T53 = 1
        T54 = 5
        T55 = rt.llamar('SUBSTR', [T52, T53, T54])
        T56 = rt.llamar('LOWER', [T55])
        T57 = '@uat.edu.mx'
        T58 = rt.concat(T56, T57)
        return T58
    rt.actualizar('alumnos', [('correo', E41)], None)


def sentencia_18():
    """UPDATE inscripciones SET calificacion = calificacion + 5 WHERE calificacion < 70;"""
    def E42(f, ctx=None):
        T59 = rt.col(f, None, 'calificacion')
        T60 = 5
        T61 = rt.suma(T59, T60)
        return T61
    def E43(f, ctx=None):
        T62 = rt.col(f, None, 'calificacion')
        T63 = 70
        T64 = rt.menor(T62, T63)
        return T64
    rt.actualizar('inscripciones', [('calificacion', E42)], E43)


def sentencia_19():
    """DELETE FROM inscripciones WHERE calificacion IS NULL;"""
    def E44(f, ctx=None):
        T65 = rt.col(f, None, 'calificacion')
        T66 = rt.es_nulo(T65)
        return T66
    rt.eliminar('inscripciones', E44)


def sentencia_20():
    """SELECT a.nombre, a.programa, a.correo, m.nombre AS materia, i.calificacion FROM inscripciones AS i INNER JOIN alumnos AS a ON i.matricula = a.matricula INNER JOIN materias AS m ON i.clave = m.clave ORDER BY a.nombre, i.calificacion DESC;"""
    R5 = rt.escanear('inscripciones', 'i')
    R6 = rt.escanear('alumnos', 'a')
    def E45(f, ctx=None):
        T67 = rt.col(f, 'i', 'matricula')
        T68 = rt.col(f, 'a', 'matricula')
        T69 = rt.igual(T67, T68)
        return T69
    R7 = rt.unir('INNER', R5, R6, E45)
    R8 = rt.escanear('materias', 'm')
    def E46(f, ctx=None):
        T70 = rt.col(f, 'i', 'clave')
        T71 = rt.col(f, 'm', 'clave')
        T72 = rt.igual(T70, T71)
        return T72
    R9 = rt.unir('INNER', R7, R8, E46)
    def E47(f, ctx=None):
        T73 = rt.col(f, 'a', 'nombre')
        return T73
    def E48(f, ctx=None):
        T74 = rt.col(f, 'a', 'programa')
        return T74
    def E49(f, ctx=None):
        T75 = rt.col(f, 'a', 'correo')
        return T75
    def E50(f, ctx=None):
        T76 = rt.col(f, 'm', 'nombre')
        return T76
    def E51(f, ctx=None):
        T77 = rt.col(f, 'i', 'calificacion')
        return T77
    R10 = rt.proyectar(R9, [('nombre', E47), ('programa', E48), ('correo', E49), ('materia', E50), ('calificacion', E51)])
    def E52(f, ctx=None):
        T78 = rt.col(f, 'a', 'nombre')
        return T78
    def E53(f, ctx=None):
        T79 = rt.col(f, 'i', 'calificacion')
        return T79
    R11 = rt.ordenar(R10, [(E52, False, None), (E53, True, None)])
    rt.mostrar(R11)


def sentencia_21():
    """TRUNCATE TABLE inscripciones;"""
    rt.truncar('inscripciones')


def sentencia_22():
    """SELECT COUNT(*) AS inscripciones_restantes FROM inscripciones;"""
    R12 = rt.escanear('inscripciones', 'inscripciones')
    R13 = rt.agrupar(R12, [])
    def E54(f, ctx=None):
        T80 = rt.agregar('COUNT', rt.grupo(f), contar_todo=True)
        return T80
    R14 = rt.proyectar(R13, [('inscripciones_restantes', E54)])
    rt.mostrar(R14)


def sentencia_23():
    """ALTER TABLE alumnos DROP COLUMN correo;"""
    rt.alterar_eliminar_columna('alumnos', 'correo')


def sentencia_24():
    """RENAME TABLE materias TO asignaturas;"""
    rt.renombrar_tabla('materias', 'asignaturas')


def sentencia_25():
    """SELECT clave, nombre, creditos FROM asignaturas ORDER BY creditos DESC;"""
    R15 = rt.escanear('asignaturas', 'asignaturas')
    def E55(f, ctx=None):
        T81 = rt.col(f, None, 'clave')
        return T81
    def E56(f, ctx=None):
        T82 = rt.col(f, None, 'nombre')
        return T82
    def E57(f, ctx=None):
        T83 = rt.col(f, None, 'creditos')
        return T83
    R16 = rt.proyectar(R15, [('clave', E55), ('nombre', E56), ('creditos', E57)])
    def E58(f, ctx=None):
        T84 = rt.col(f, None, 'creditos')
        return T84
    R17 = rt.ordenar(R16, [(E58, True, None)])
    rt.mostrar(R17)


def sentencia_26():
    """DROP INDEX idx_inscripcion;"""
    rt.eliminar_objeto('INDEX', 'idx_inscripcion', None)


def sentencia_27():
    """DROP TABLE inscripciones;"""
    rt.eliminar_objeto('TABLE', 'inscripciones', None)


def sentencia_28():
    """DROP TABLE alumnos;"""
    rt.eliminar_objeto('TABLE', 'alumnos', None)


def sentencia_29():
    """DROP SCHEMA academico;"""
    rt.eliminar_objeto('SCHEMA', 'academico', None)

SENTENCIAS = [
    (1, 8, 'CREATE DATABASE escuela;', sentencia_1),
    (2, 9, 'CREATE SCHEMA academico;', sentencia_2),
    (3, 11, 'CREATE TABLE alumnos ( matricula INT PRIMARY KEY, nombre VARCHAR(40...', sentencia_3),
    (4, 18, 'CREATE TABLE materias ( clave VARCHAR(8) PRIMARY KEY, nombre VARCHA...', sentencia_4),
    (5, 24, 'CREATE TABLE inscripciones ( id INT AUTO_INCREMENT PRIMARY KEY, mat...', sentencia_5),
    (6, 34, 'CREATE UNIQUE INDEX idx_inscripcion ON inscripciones (matricula, cl...', sentencia_6),
    (7, 36, "INSERT INTO alumnos (matricula, nombre, promedio) VALUES (1001, 'An...", sentencia_7),
    (8, 38, "INSERT INTO alumnos VALUES (1004, 'Diego Fuentes', 'IME', 8.8);", sentencia_8),
    (9, 40, "INSERT INTO materias (clave, nombre, creditos) VALUES ('PSB2', 'Pro...", sentencia_9),
    (10, 42, "INSERT INTO materias (clave, nombre) VALUES ('RED', 'Redes de Compu...", sentencia_10),
    (11, 44, 'INSERT INTO inscripciones (matricula, clave, calificacion) VALUES (...', sentencia_11),
    (12, 48, 'SELECT * FROM alumnos;', sentencia_12),
    (13, 49, 'SELECT * FROM inscripciones;', sentencia_13),
    (14, 52, 'ALTER TABLE alumnos ADD COLUMN correo VARCHAR(60);', sentencia_14),
    (15, 53, 'ALTER TABLE alumnos RENAME COLUMN carrera TO programa;', sentencia_15),
    (16, 54, 'ALTER TABLE materias ALTER COLUMN creditos BIGINT;', sentencia_16),
    (17, 56, "UPDATE alumnos SET correo = LOWER(SUBSTR(nombre, 1, 5)) || '@uat.ed...", sentencia_17),
    (18, 57, 'UPDATE inscripciones SET calificacion = calificacion + 5 WHERE cali...', sentencia_18),
    (19, 58, 'DELETE FROM inscripciones WHERE calificacion IS NULL;', sentencia_19),
    (20, 60, 'SELECT a.nombre, a.programa, a.correo, m.nombre AS materia, i.calif...', sentencia_20),
    (21, 66, 'TRUNCATE TABLE inscripciones;', sentencia_21),
    (22, 67, 'SELECT COUNT(*) AS inscripciones_restantes FROM inscripciones;', sentencia_22),
    (23, 69, 'ALTER TABLE alumnos DROP COLUMN correo;', sentencia_23),
    (24, 70, 'RENAME TABLE materias TO asignaturas;', sentencia_24),
    (25, 71, 'SELECT clave, nombre, creditos FROM asignaturas ORDER BY creditos D...', sentencia_25),
    (26, 73, 'DROP INDEX idx_inscripcion;', sentencia_26),
    (27, 74, 'DROP TABLE inscripciones;', sentencia_27),
    (28, 75, 'DROP TABLE alumnos;', sentencia_28),
    (29, 76, 'DROP SCHEMA academico;', sentencia_29),
]


if __name__ == "__main__":
    rt.ejecutar(SENTENCIAS)
