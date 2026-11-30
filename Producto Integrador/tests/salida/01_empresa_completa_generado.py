"""
Código Python generado automáticamente por el transpilador SQL -> Python
Archivo fuente: 01_empresa_completa.sql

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
    """DECLARE tasa_isr DECIMAL(5,2) = 0.10;"""
    def E1(f, ctx=None):
        T1 = 0.1
        return T1
    rt.declarar('tasa_isr', 'DECIMAL(5,2)', E1({}))


def sentencia_2():
    """DECLARE bono_base INT = 500;"""
    def E2(f, ctx=None):
        T2 = 500
        return T2
    rt.declarar('bono_base', 'INT', E2({}))


def sentencia_3():
    """CREATE TABLE departamentos ( id INT PRIMARY KEY, nombre VARCHAR(30) NOT NULL UNIQUE, presupuesto DECIMAL(12,2) DEFAULT 0 );"""
    def E3(f, ctx=None):
        T3 = 0
        return T3
    rt.crear_tabla('departamentos', [
        {'nombre': 'id', 'tipo': 'INT', 'pk': True},
        {'nombre': 'nombre', 'tipo': 'VARCHAR(30)', 'no_nulo': True, 'unico': True},
        {'nombre': 'presupuesto', 'tipo': 'DECIMAL(12,2)', 'default': E3},
    ])


def sentencia_4():
    """CREATE TABLE empleados ( id INT AUTO_INCREMENT PRIMARY KEY, nombre VARCHAR(40) NOT NULL, salario DECIMAL(10,2) CHECK (salario > 0), antiguedad INT DEFAULT 0, dept_id INT REFERENCES departamentos(id), activo BOOLEAN DEFAULT TRUE );"""
    def E4(f, ctx=None):
        T4 = rt.col(f, None, 'salario')
        T5 = 0
        T6 = rt.mayor(T4, T5)
        return T6
    def E5(f, ctx=None):
        T7 = 0
        return T7
    def E6(f, ctx=None):
        T8 = True
        return T8
    rt.crear_tabla('empleados', [
        {'nombre': 'id', 'tipo': 'INT', 'pk': True, 'auto': True},
        {'nombre': 'nombre', 'tipo': 'VARCHAR(40)', 'no_nulo': True},
        {'nombre': 'salario', 'tipo': 'DECIMAL(10,2)', 'check': E4},
        {'nombre': 'antiguedad', 'tipo': 'INT', 'default': E5},
        {'nombre': 'dept_id', 'tipo': 'INT', 'referencia': ('departamentos', 'id')},
        {'nombre': 'activo', 'tipo': 'BOOLEAN', 'default': E6},
    ])


def sentencia_5():
    """INSERT INTO departamentos (id, nombre, presupuesto) VALUES (1, 'Ventas', 300000), (2, 'Sistemas', 500000), (3, 'Compras', 150000);"""
    def E7(f, ctx=None):
        T9 = 1
        return T9
    def E8(f, ctx=None):
        T10 = 'Ventas'
        return T10
    def E9(f, ctx=None):
        T11 = 300000
        return T11
    rt.insertar('departamentos', ['id', 'nombre', 'presupuesto'], [E7({}), E8({}), E9({})])
    def E10(f, ctx=None):
        T12 = 2
        return T12
    def E11(f, ctx=None):
        T13 = 'Sistemas'
        return T13
    def E12(f, ctx=None):
        T14 = 500000
        return T14
    rt.insertar('departamentos', ['id', 'nombre', 'presupuesto'], [E10({}), E11({}), E12({})])
    def E13(f, ctx=None):
        T15 = 3
        return T15
    def E14(f, ctx=None):
        T16 = 'Compras'
        return T16
    def E15(f, ctx=None):
        T17 = 150000
        return T17
    rt.insertar('departamentos', ['id', 'nombre', 'presupuesto'], [E13({}), E14({}), E15({})])


def sentencia_6():
    """INSERT INTO empleados (nombre, salario, antiguedad, dept_id) VALUES ('Ana', 45000, 2, 1), ('Luis', 120000, 8, 2), ('Marta', 98000, 5, 2), ('Pedro', 30000, 1, 1), ('Sofia', 150000, 12, 2), ('Jorge', 52000, 3, 3);"""
    def E16(f, ctx=None):
        T18 = 'Ana'
        return T18
    def E17(f, ctx=None):
        T19 = 45000
        return T19
    def E18(f, ctx=None):
        T20 = 2
        return T20
    def E19(f, ctx=None):
        T21 = 1
        return T21
    rt.insertar('empleados', ['nombre', 'salario', 'antiguedad', 'dept_id'], [E16({}), E17({}), E18({}), E19({})])
    def E20(f, ctx=None):
        T22 = 'Luis'
        return T22
    def E21(f, ctx=None):
        T23 = 120000
        return T23
    def E22(f, ctx=None):
        T24 = 8
        return T24
    def E23(f, ctx=None):
        T25 = 2
        return T25
    rt.insertar('empleados', ['nombre', 'salario', 'antiguedad', 'dept_id'], [E20({}), E21({}), E22({}), E23({})])
    def E24(f, ctx=None):
        T26 = 'Marta'
        return T26
    def E25(f, ctx=None):
        T27 = 98000
        return T27
    def E26(f, ctx=None):
        T28 = 5
        return T28
    def E27(f, ctx=None):
        T29 = 2
        return T29
    rt.insertar('empleados', ['nombre', 'salario', 'antiguedad', 'dept_id'], [E24({}), E25({}), E26({}), E27({})])
    def E28(f, ctx=None):
        T30 = 'Pedro'
        return T30
    def E29(f, ctx=None):
        T31 = 30000
        return T31
    def E30(f, ctx=None):
        T32 = 1
        return T32
    def E31(f, ctx=None):
        T33 = 1
        return T33
    rt.insertar('empleados', ['nombre', 'salario', 'antiguedad', 'dept_id'], [E28({}), E29({}), E30({}), E31({})])
    def E32(f, ctx=None):
        T34 = 'Sofia'
        return T34
    def E33(f, ctx=None):
        T35 = 150000
        return T35
    def E34(f, ctx=None):
        T36 = 12
        return T36
    def E35(f, ctx=None):
        T37 = 2
        return T37
    rt.insertar('empleados', ['nombre', 'salario', 'antiguedad', 'dept_id'], [E32({}), E33({}), E34({}), E35({})])
    def E36(f, ctx=None):
        T38 = 'Jorge'
        return T38
    def E37(f, ctx=None):
        T39 = 52000
        return T39
    def E38(f, ctx=None):
        T40 = 3
        return T40
    def E39(f, ctx=None):
        T41 = 3
        return T41
    rt.insertar('empleados', ['nombre', 'salario', 'antiguedad', 'dept_id'], [E36({}), E37({}), E38({}), E39({})])


def sentencia_7():
    """CREATE FUNCTION impuesto(monto DECIMAL(10,2)) DECIMAL(10,2) BEGIN DECLARE extra DECIMAL(5,2) = 0.05; SELECT CASE WHEN monto > 100000 THEN monto * (tasa_isr + extra) ELSE monto * tasa_isr END; END;"""
    def P1(*args):   # impuesto
        with rt.alcance_local(['monto'], args):
            def E40(f, ctx=None):
                T42 = 0.05
                return T42
            rt.declarar('extra', 'DECIMAL(5,2)', E40({}))
            R1 = [{}]
            def E41(f, ctx=None):
                T44 = rt.col(f, None, 'monto')
                T45 = 100000
                T46 = rt.mayor(T44, T45)
                if T46 is True:
                    T47 = rt.col(f, None, 'monto')
                    T48 = rt.col(f, None, 'tasa_isr')
                    T49 = rt.col(f, None, 'extra')
                    T50 = rt.suma(T48, T49)
                    T51 = rt.mult(T47, T50)
                    T43 = T51
                else:
                    T52 = rt.col(f, None, 'monto')
                    T53 = rt.col(f, None, 'tasa_isr')
                    T54 = rt.mult(T52, T53)
                    T43 = T54
                return T43
            R2 = rt.proyectar(R1, [('case', E41)])
            return rt.escalar(R2)
    rt.crear_procedimiento('impuesto', P1, 'FUNCTION')


def sentencia_8():
    """CREATE FUNCTION bono(salario DECIMAL(10,2), anios INT) INT BEGIN SELECT CASE WHEN anios >= 10 THEN CASE WHEN salario > 100000 THEN bono_base * 4 ELSE bono_base * 3 END WHEN anios >= 3 THEN bono_base * 2 ELSE bono_base END; END;"""
    def P2(*args):   # bono
        with rt.alcance_local(['salario', 'anios'], args):
            R3 = [{}]
            def E42(f, ctx=None):
                T56 = rt.col(f, None, 'anios')
                T57 = 10
                T58 = rt.mayor_igual(T56, T57)
                if T58 is True:
                    T60 = rt.col(f, None, 'salario')
                    T61 = 100000
                    T62 = rt.mayor(T60, T61)
                    if T62 is True:
                        T63 = rt.col(f, None, 'bono_base')
                        T64 = 4
                        T65 = rt.mult(T63, T64)
                        T59 = T65
                    else:
                        T66 = rt.col(f, None, 'bono_base')
                        T67 = 3
                        T68 = rt.mult(T66, T67)
                        T59 = T68
                    T55 = T59
                else:
                    T69 = rt.col(f, None, 'anios')
                    T70 = 3
                    T71 = rt.mayor_igual(T69, T70)
                    if T71 is True:
                        T72 = rt.col(f, None, 'bono_base')
                        T73 = 2
                        T74 = rt.mult(T72, T73)
                        T55 = T74
                    else:
                        T75 = rt.col(f, None, 'bono_base')
                        T55 = T75
                return T55
            R4 = rt.proyectar(R3, [('case', E42)])
            return rt.escalar(R4)
    rt.crear_procedimiento('bono', P2, 'FUNCTION')


def sentencia_9():
    """CREATE FUNCTION factorial(n INT) INT BEGIN SELECT CASE WHEN n <= 1 THEN 1 ELSE n * factorial(n - 1) END; END;"""
    def P3(*args):   # factorial
        with rt.alcance_local(['n'], args):
            R5 = [{}]
            def E43(f, ctx=None):
                T77 = rt.col(f, None, 'n')
                T78 = 1
                T79 = rt.menor_igual(T77, T78)
                if T79 is True:
                    T80 = 1
                    T76 = T80
                else:
                    T81 = rt.col(f, None, 'n')
                    T82 = rt.col(f, None, 'n')
                    T83 = 1
                    T84 = rt.resta(T82, T83)
                    T85 = rt.llamar('FACTORIAL', [T84])
                    T86 = rt.mult(T81, T85)
                    T76 = T86
                return T76
            R6 = rt.proyectar(R5, [('case', E43)])
            return rt.escalar(R6)
    rt.crear_procedimiento('factorial', P3, 'FUNCTION')


def sentencia_10():
    """SELECT factorial(5) AS cinco_factorial, factorial(10) AS diez_factorial;"""
    R7 = [{}]
    def E44(f, ctx=None):
        T87 = 5
        T88 = rt.llamar('FACTORIAL', [T87])
        return T88
    def E45(f, ctx=None):
        T89 = 10
        T90 = rt.llamar('FACTORIAL', [T89])
        return T90
    R8 = rt.proyectar(R7, [('cinco_factorial', E44), ('diez_factorial', E45)])
    rt.mostrar(R8)


def sentencia_11():
    """SELECT e.nombre, d.nombre AS departamento, e.salario, impuesto(e.salario) AS isr, bono(e.salario, e.antiguedad) AS bono, e.salario - impuesto(e.salario) + bono(e.salario, e.antiguedad) AS neto FROM empleados AS e INNER JOIN departamentos AS d ON e.dept_id = d.id WHERE e.activo = TRUE AND e.salario BETWEEN 40000 AND 160000 ORDER BY neto DESC;"""
    R9 = rt.escanear('empleados', 'e')
    R10 = rt.escanear('departamentos', 'd')
    def E46(f, ctx=None):
        T91 = rt.col(f, 'e', 'dept_id')
        T92 = rt.col(f, 'd', 'id')
        T93 = rt.igual(T91, T92)
        return T93
    R11 = rt.unir('INNER', R9, R10, E46)
    def E47(f, ctx=None):
        T94 = rt.col(f, 'e', 'activo')
        T95 = True
        T96 = rt.igual(T94, T95)
        T97 = rt.col(f, 'e', 'salario')
        T98 = 40000
        T99 = 160000
        T100 = rt.mayor_igual(T97, T98)
        T101 = rt.menor_igual(T97, T99)
        T102 = rt.y(T100, T101)
        T103 = rt.y(T96, T102)
        return T103
    R12 = rt.filtrar(R11, E47)
    def E48(f, ctx=None):
        T104 = rt.col(f, 'e', 'nombre')
        return T104
    def E49(f, ctx=None):
        T105 = rt.col(f, 'd', 'nombre')
        return T105
    def E50(f, ctx=None):
        T106 = rt.col(f, 'e', 'salario')
        return T106
    def E51(f, ctx=None):
        T107 = rt.col(f, 'e', 'salario')
        T108 = rt.llamar('IMPUESTO', [T107])
        return T108
    def E52(f, ctx=None):
        T109 = rt.col(f, 'e', 'salario')
        T110 = rt.col(f, 'e', 'antiguedad')
        T111 = rt.llamar('BONO', [T109, T110])
        return T111
    def E53(f, ctx=None):
        T112 = rt.col(f, 'e', 'salario')
        T113 = rt.col(f, 'e', 'salario')
        T114 = rt.llamar('IMPUESTO', [T113])
        T115 = rt.resta(T112, T114)
        T116 = rt.col(f, 'e', 'salario')
        T117 = rt.col(f, 'e', 'antiguedad')
        T118 = rt.llamar('BONO', [T116, T117])
        T119 = rt.suma(T115, T118)
        return T119
    R13 = rt.proyectar(R12, [('nombre', E48), ('departamento', E49), ('salario', E50), ('isr', E51), ('bono', E52), ('neto', E53)])
    def E54(f, ctx=None):
        T120 = rt.col(f, None, 'neto')
        return T120
    R14 = rt.ordenar(R13, [(E54, True, None)])
    rt.mostrar(R14)


def sentencia_12():
    """SELECT d.nombre AS departamento, COUNT(e.id) AS empleados, SUM(e.salario) AS nomina, ROUND(AVG(e.salario), 2) AS promedio FROM departamentos AS d LEFT JOIN empleados AS e ON e.dept_id = d.id GROUP BY d.nombre HAVING COUNT(e.id) > 0 ORDER BY nomina DESC;"""
    R15 = rt.escanear('departamentos', 'd')
    R16 = rt.escanear('empleados', 'e')
    def E55(f, ctx=None):
        T121 = rt.col(f, 'e', 'dept_id')
        T122 = rt.col(f, 'd', 'id')
        T123 = rt.igual(T121, T122)
        return T123
    R17 = rt.unir('LEFT', R15, R16, E55)
    def E56(f, ctx=None):
        T124 = rt.col(f, 'd', 'nombre')
        return T124
    R18 = rt.agrupar(R17, [E56])
    def E58(f, ctx=None):
        T125 = rt.col(f, 'e', 'id')
        return T125
    def E57(f, ctx=None):
        T126 = rt.agregar('COUNT', [E58(x, ctx) for x in rt.grupo(f)])
        T127 = 0
        T128 = rt.mayor(T126, T127)
        return T128
    R19 = rt.filtrar(R18, E57)
    def E59(f, ctx=None):
        T129 = rt.col(f, 'd', 'nombre')
        return T129
    def E61(f, ctx=None):
        T130 = rt.col(f, 'e', 'id')
        return T130
    def E60(f, ctx=None):
        T131 = rt.agregar('COUNT', [E61(x, ctx) for x in rt.grupo(f)])
        return T131
    def E63(f, ctx=None):
        T132 = rt.col(f, 'e', 'salario')
        return T132
    def E62(f, ctx=None):
        T133 = rt.agregar('SUM', [E63(x, ctx) for x in rt.grupo(f)])
        return T133
    def E65(f, ctx=None):
        T134 = rt.col(f, 'e', 'salario')
        return T134
    def E64(f, ctx=None):
        T135 = rt.agregar('AVG', [E65(x, ctx) for x in rt.grupo(f)])
        T136 = 2
        T137 = rt.llamar('ROUND', [T135, T136])
        return T137
    R20 = rt.proyectar(R19, [('departamento', E59), ('empleados', E60), ('nomina', E62), ('promedio', E64)])
    def E66(f, ctx=None):
        T138 = rt.col(f, None, 'nomina')
        return T138
    R21 = rt.ordenar(R20, [(E66, True, None)])
    rt.mostrar(R21)


def sentencia_13():
    """SELECT e.nombre, e.salario FROM empleados AS e WHERE e.salario > (SELECT AVG(x.salario) FROM empleados AS x WHERE x.dept_id = e.dept_id) ORDER BY e.salario DESC;"""
    R22 = rt.escanear('empleados', 'e')
    def S1(exterior):   # subconsulta
        with rt.fila_exterior(exterior):
            R23 = rt.escanear('empleados', 'x')
            def E68(f, ctx=None):
                T140 = rt.col(f, 'x', 'dept_id')
                T141 = rt.col(f, 'e', 'dept_id')
                T142 = rt.igual(T140, T141)
                return T142
            R24 = rt.filtrar(R23, E68)
            R25 = rt.agrupar(R24, [])
            def E70(f, ctx=None):
                T143 = rt.col(f, 'x', 'salario')
                return T143
            def E69(f, ctx=None):
                T144 = rt.agregar('AVG', [E70(x, ctx) for x in rt.grupo(f)])
                return T144
            R26 = rt.proyectar(R25, [('avg', E69)])
            return R26
    def E67(f, ctx=None):
        T139 = rt.col(f, 'e', 'salario')
        T145 = rt.escalar(S1(f))
        T146 = rt.mayor(T139, T145)
        return T146
    R27 = rt.filtrar(R22, E67)
    def E71(f, ctx=None):
        T147 = rt.col(f, 'e', 'nombre')
        return T147
    def E72(f, ctx=None):
        T148 = rt.col(f, 'e', 'salario')
        return T148
    R28 = rt.proyectar(R27, [('nombre', E71), ('salario', E72)])
    def E73(f, ctx=None):
        T149 = rt.col(f, 'e', 'salario')
        return T149
    R29 = rt.ordenar(R28, [(E73, True, None)])
    rt.mostrar(R29)


def sentencia_14():
    """UPDATE empleados SET salario = salario * 1.05 WHERE antiguedad >= 5 AND dept_id = 2;"""
    def E74(f, ctx=None):
        T150 = rt.col(f, None, 'salario')
        T151 = 1.05
        T152 = rt.mult(T150, T151)
        return T152
    def E75(f, ctx=None):
        T153 = rt.col(f, None, 'antiguedad')
        T154 = 5
        T155 = rt.mayor_igual(T153, T154)
        T156 = rt.col(f, None, 'dept_id')
        T157 = 2
        T158 = rt.igual(T156, T157)
        T159 = rt.y(T155, T158)
        return T159
    rt.actualizar('empleados', [('salario', E74)], E75)


def sentencia_15():
    """DELETE FROM empleados WHERE salario < 35000;"""
    def E76(f, ctx=None):
        T160 = rt.col(f, None, 'salario')
        T161 = 35000
        T162 = rt.menor(T160, T161)
        return T162
    rt.eliminar('empleados', E76)


def sentencia_16():
    """SELECT nombre, salario, antiguedad FROM empleados ORDER BY salario DESC;"""
    R30 = rt.escanear('empleados', 'empleados')
    def E77(f, ctx=None):
        T163 = rt.col(f, None, 'nombre')
        return T163
    def E78(f, ctx=None):
        T164 = rt.col(f, None, 'salario')
        return T164
    def E79(f, ctx=None):
        T165 = rt.col(f, None, 'antiguedad')
        return T165
    R31 = rt.proyectar(R30, [('nombre', E77), ('salario', E78), ('antiguedad', E79)])
    def E80(f, ctx=None):
        T166 = rt.col(f, None, 'salario')
        return T166
    R32 = rt.ordenar(R31, [(E80, True, None)])
    rt.mostrar(R32)


def sentencia_17():
    """SELECT tasa_isr AS tasa_global, bono_base AS bono_global, impuesto(200000) AS isr_200k;"""
    R33 = [{}]
    def E81(f, ctx=None):
        T167 = rt.col(f, None, 'tasa_isr')
        return T167
    def E82(f, ctx=None):
        T168 = rt.col(f, None, 'bono_base')
        return T168
    def E83(f, ctx=None):
        T169 = 200000
        T170 = rt.llamar('IMPUESTO', [T169])
        return T170
    R34 = rt.proyectar(R33, [('tasa_global', E81), ('bono_global', E82), ('isr_200k', E83)])
    rt.mostrar(R34)

SENTENCIAS = [
    (1, 12, 'DECLARE tasa_isr DECIMAL(5,2) = 0.10;', sentencia_1),
    (2, 13, 'DECLARE bono_base INT = 500;', sentencia_2),
    (3, 15, 'CREATE TABLE departamentos ( id INT PRIMARY KEY, nombre VARCHAR(30)...', sentencia_3),
    (4, 21, 'CREATE TABLE empleados ( id INT AUTO_INCREMENT PRIMARY KEY, nombre ...', sentencia_4),
    (5, 30, "INSERT INTO departamentos (id, nombre, presupuesto) VALUES (1, 'Ven...", sentencia_5),
    (6, 33, 'INSERT INTO empleados (nombre, salario, antiguedad, dept_id) VALUES...', sentencia_6),
    (7, 38, 'CREATE FUNCTION impuesto(monto DECIMAL(10,2)) DECIMAL(10,2) BEGIN D...', sentencia_7),
    (8, 46, 'CREATE FUNCTION bono(salario DECIMAL(10,2), anios INT) INT BEGIN SE...', sentencia_8),
    (9, 56, 'CREATE FUNCTION factorial(n INT) INT BEGIN SELECT CASE WHEN n <= 1 ...', sentencia_9),
    (10, 60, 'SELECT factorial(5) AS cinco_factorial, factorial(10) AS diez_facto...', sentencia_10),
    (11, 63, 'SELECT e.nombre, d.nombre AS departamento, e.salario, impuesto(e.sa...', sentencia_11),
    (12, 73, 'SELECT d.nombre AS departamento, COUNT(e.id) AS empleados, SUM(e.sa...', sentencia_12),
    (13, 82, 'SELECT e.nombre, e.salario FROM empleados AS e WHERE e.salario > (S...', sentencia_13),
    (14, 87, 'UPDATE empleados SET salario = salario * 1.05 WHERE antiguedad >= 5...', sentencia_14),
    (15, 88, 'DELETE FROM empleados WHERE salario < 35000;', sentencia_15),
    (16, 90, 'SELECT nombre, salario, antiguedad FROM empleados ORDER BY salario ...', sentencia_16),
    (17, 93, 'SELECT tasa_isr AS tasa_global, bono_base AS bono_global, impuesto(...', sentencia_17),
]


if __name__ == "__main__":
    rt.ejecutar(SENTENCIAS)
