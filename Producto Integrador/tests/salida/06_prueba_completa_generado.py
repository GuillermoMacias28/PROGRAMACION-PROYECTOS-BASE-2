"""
Código Python generado automáticamente por el transpilador SQL -> Python
Archivo fuente: 06_prueba_completa.sql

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
    """CREATE TABLE departamentos ( id INT PRIMARY KEY, nombre VARCHAR(50) NOT NULL );"""
    rt.crear_tabla('departamentos', [
        {'nombre': 'id', 'tipo': 'INT', 'pk': True},
        {'nombre': 'nombre', 'tipo': 'VARCHAR(50)', 'no_nulo': True},
    ])


def sentencia_2():
    """CREATE TABLE empleados ( id INT PRIMARY KEY, nombre VARCHAR(50) NOT NULL, salario DECIMAL(10, 2) DEFAULT 0, dept_id INT REFERENCES departamentos(id), activo BOOLEAN );"""
    def E1(f, ctx=None):
        T1 = 0
        return T1
    rt.crear_tabla('empleados', [
        {'nombre': 'id', 'tipo': 'INT', 'pk': True},
        {'nombre': 'nombre', 'tipo': 'VARCHAR(50)', 'no_nulo': True},
        {'nombre': 'salario', 'tipo': 'DECIMAL(10,2)', 'default': E1},
        {'nombre': 'dept_id', 'tipo': 'INT', 'referencia': ('departamentos', 'id')},
        {'nombre': 'activo', 'tipo': 'BOOLEAN'},
    ])


def sentencia_3():
    """CREATE INDEX idx_dept ON empleados (dept_id);"""
    rt.crear_indice('idx_dept', 'empleados', ['dept_id'], unico=False)


def sentencia_4():
    """GRANT SELECT, UPDATE ON empleados TO analista;"""
    rt.otorgar(['SELECT', 'UPDATE'], 'empleados', ['analista'])


def sentencia_5():
    """REVOKE DELETE ON empleados FROM analista;"""
    rt.revocar(['DELETE'], 'empleados', ['analista'])


def sentencia_6():
    """BEGIN TRANSACTION;"""
    rt.iniciar_transaccion(None)


def sentencia_7():
    """DECLARE contador INT;"""
    rt.declarar('contador', 'INT', None)


def sentencia_8():
    """INSERT INTO departamentos (id, nombre) VALUES (1, 'Ventas');"""
    def E2(f, ctx=None):
        T2 = 1
        return T2
    def E3(f, ctx=None):
        T3 = 'Ventas'
        return T3
    rt.insertar('departamentos', ['id', 'nombre'], [E2({}), E3({})])


def sentencia_9():
    """INSERT INTO empleados (id, nombre, salario, dept_id, activo) VALUES (1, 'Ana', 45000, 1, TRUE);"""
    def E4(f, ctx=None):
        T4 = 1
        return T4
    def E5(f, ctx=None):
        T5 = 'Ana'
        return T5
    def E6(f, ctx=None):
        T6 = 45000
        return T6
    def E7(f, ctx=None):
        T7 = 1
        return T7
    def E8(f, ctx=None):
        T8 = True
        return T8
    rt.insertar('empleados', ['id', 'nombre', 'salario', 'dept_id', 'activo'], [E4({}), E5({}), E6({}), E7({}), E8({})])


def sentencia_10():
    """UPDATE empleados SET salario = salario * 1.1 WHERE dept_id = 1;"""
    def E9(f, ctx=None):
        T9 = rt.col(f, None, 'salario')
        T10 = 1.1
        T11 = rt.mult(T9, T10)
        return T11
    def E10(f, ctx=None):
        T12 = rt.col(f, None, 'dept_id')
        T13 = 1
        T14 = rt.igual(T12, T13)
        return T14
    rt.actualizar('empleados', [('salario', E9)], E10)


def sentencia_11():
    """WITH EstadisticasDept AS ( SELECT e.dept_id, COUNT(e.id) AS total_empleados, AVG(e.salario) OVER (PARTITION BY e.dept_id) AS salario_promedio, CASE WHEN e.salario > 100000 THEN 'Alto' ELSE 'Normal' END AS clasificacion FROM empleados AS e WHERE e.activo = TRUE GROUP BY e.dept_id, e.salario ) SELECT ed.dept_id, ed.total_empleados, d.nombre FROM EstadisticasDept AS ed INNER JOIN departamentos AS d ON ed.dept_id = d.id WHERE ed.total_empleados > 0 ORDER BY ed.dept_id DESC;"""
    R1 = rt.escanear('empleados', 'e')
    def E11(f, ctx=None):
        T15 = rt.col(f, 'e', 'activo')
        T16 = True
        T17 = rt.igual(T15, T16)
        return T17
    R2 = rt.filtrar(R1, E11)
    def E12(f, ctx=None):
        T18 = rt.col(f, 'e', 'dept_id')
        return T18
    def E13(f, ctx=None):
        T19 = rt.col(f, 'e', 'salario')
        return T19
    R3 = rt.agrupar(R2, [E12, E13])
    def E14(f, ctx=None):
        T20 = rt.col(f, 'e', 'dept_id')
        return T20
    def E16(f, ctx=None):
        T21 = rt.col(f, 'e', 'id')
        return T21
    def E15(f, ctx=None):
        T22 = rt.agregar('COUNT', [E16(x, ctx) for x in rt.grupo(f)])
        return T22
    def E18(f, ctx=None):
        T23 = rt.col(f, 'e', 'salario')
        return T23
    def E19(f, ctx=None):
        T24 = rt.col(f, 'e', 'dept_id')
        return T24
    def E17(f, ctx=None):
        T25 = rt.ventana('AVG', f, ctx, E18, [E19], [])
        return T25
    def E20(f, ctx=None):
        T27 = rt.col(f, 'e', 'salario')
        T28 = 100000
        T29 = rt.mayor(T27, T28)
        if T29 is True:
            T30 = 'Alto'
            T26 = T30
        else:
            T31 = 'Normal'
            T26 = T31
        return T26
    R4 = rt.proyectar(R3, [('dept_id', E14), ('total_empleados', E15), ('salario_promedio', E17), ('clasificacion', E20)])
    rt.CTES['estadisticasdept'] = R4
    R5 = rt.escanear('EstadisticasDept', 'ed')
    R6 = rt.escanear('departamentos', 'd')
    def E21(f, ctx=None):
        T32 = rt.col(f, 'ed', 'dept_id')
        T33 = rt.col(f, 'd', 'id')
        T34 = rt.igual(T32, T33)
        return T34
    R7 = rt.unir('INNER', R5, R6, E21)
    def E22(f, ctx=None):
        T35 = rt.col(f, 'ed', 'total_empleados')
        T36 = 0
        T37 = rt.mayor(T35, T36)
        return T37
    R8 = rt.filtrar(R7, E22)
    def E23(f, ctx=None):
        T38 = rt.col(f, 'ed', 'dept_id')
        return T38
    def E24(f, ctx=None):
        T39 = rt.col(f, 'ed', 'total_empleados')
        return T39
    def E25(f, ctx=None):
        T40 = rt.col(f, 'd', 'nombre')
        return T40
    R9 = rt.proyectar(R8, [('dept_id', E23), ('total_empleados', E24), ('nombre', E25)])
    def E26(f, ctx=None):
        T41 = rt.col(f, 'ed', 'dept_id')
        return T41
    R10 = rt.ordenar(R9, [(E26, True, None)])
    rt.mostrar(R10)


def sentencia_12():
    """SELECT nombre FROM empleados WHERE dept_id IN (SELECT id FROM departamentos WHERE nombre = 'Ventas');"""
    R11 = rt.escanear('empleados', 'empleados')
    def S1(exterior):   # subconsulta
        with rt.fila_exterior(exterior):
            R12 = rt.escanear('departamentos', 'departamentos')
            def E28(f, ctx=None):
                T43 = rt.col(f, None, 'nombre')
                T44 = 'Ventas'
                T45 = rt.igual(T43, T44)
                return T45
            R13 = rt.filtrar(R12, E28)
            def E29(f, ctx=None):
                T46 = rt.col(f, None, 'id')
                return T46
            R14 = rt.proyectar(R13, [('id', E29)])
            return R14
    def E27(f, ctx=None):
        T42 = rt.col(f, None, 'dept_id')
        T47 = rt.en_relacion(T42, S1(f))
        return T47
    R15 = rt.filtrar(R11, E27)
    def E30(f, ctx=None):
        T48 = rt.col(f, None, 'nombre')
        return T48
    R16 = rt.proyectar(R15, [('nombre', E30)])
    rt.mostrar(R16)


def sentencia_13():
    """DELETE FROM empleados WHERE activo = FALSE;"""
    def E31(f, ctx=None):
        T49 = rt.col(f, None, 'activo')
        T50 = False
        T51 = rt.igual(T49, T50)
        return T51
    rt.eliminar('empleados', E31)


def sentencia_14():
    """ALTER TABLE empleados ADD COLUMN correo VARCHAR(100);"""
    rt.alterar_agregar_columna('empleados', {'nombre': 'correo', 'tipo': 'VARCHAR(100)'})


def sentencia_15():
    """TRUNCATE TABLE empleados;"""
    rt.truncar('empleados')


def sentencia_16():
    """DROP TABLE empleados;"""
    rt.eliminar_objeto('TABLE', 'empleados', None)


def sentencia_17():
    """COMMIT;"""
    rt.confirmar()

SENTENCIAS = [
    (1, 6, 'CREATE TABLE departamentos ( id INT PRIMARY KEY, nombre VARCHAR(50)...', sentencia_1),
    (2, 11, 'CREATE TABLE empleados ( id INT PRIMARY KEY, nombre VARCHAR(50) NOT...', sentencia_2),
    (3, 19, 'CREATE INDEX idx_dept ON empleados (dept_id);', sentencia_3),
    (4, 22, 'GRANT SELECT, UPDATE ON empleados TO analista;', sentencia_4),
    (5, 23, 'REVOKE DELETE ON empleados FROM analista;', sentencia_5),
    (6, 26, 'BEGIN TRANSACTION;', sentencia_6),
    (7, 29, 'DECLARE contador INT;', sentencia_7),
    (8, 31, "INSERT INTO departamentos (id, nombre) VALUES (1, 'Ventas');", sentencia_8),
    (9, 32, 'INSERT INTO empleados (id, nombre, salario, dept_id, activo) VALUES...', sentencia_9),
    (10, 35, 'UPDATE empleados SET salario = salario * 1.1 WHERE dept_id = 1;', sentencia_10),
    (11, 38, 'WITH EstadisticasDept AS ( SELECT e.dept_id, COUNT(e.id) AS total_e...', sentencia_11),
    (12, 58, 'SELECT nombre FROM empleados WHERE dept_id IN (SELECT id FROM depar...', sentencia_12),
    (13, 61, 'DELETE FROM empleados WHERE activo = FALSE;', sentencia_13),
    (14, 64, 'ALTER TABLE empleados ADD COLUMN correo VARCHAR(100);', sentencia_14),
    (15, 65, 'TRUNCATE TABLE empleados;', sentencia_15),
    (16, 66, 'DROP TABLE empleados;', sentencia_16),
    (17, 68, 'COMMIT;', sentencia_17),
]


if __name__ == "__main__":
    rt.ejecutar(SENTENCIAS)
