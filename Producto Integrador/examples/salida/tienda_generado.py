"""
Código Python generado automáticamente por el transpilador SQL -> Python
Archivo fuente: tienda.sql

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
    """DECLARE iva DECIMAL(4,2) = 0.16;"""
    def E1(f, ctx=None):
        T1 = 0.16
        return T1
    rt.declarar('iva', 'DECIMAL(4,2)', E1({}))


def sentencia_2():
    """CREATE TABLE productos ( clave VARCHAR(10) PRIMARY KEY, nombre VARCHAR(40) NOT NULL, linea VARCHAR(15) NOT NULL, precio DECIMAL(10,2) CHECK (precio > 0), existencia INT DEFAULT 0 );"""
    def E2(f, ctx=None):
        T2 = rt.col(f, None, 'precio')
        T3 = 0
        T4 = rt.mayor(T2, T3)
        return T4
    def E3(f, ctx=None):
        T5 = 0
        return T5
    rt.crear_tabla('productos', [
        {'nombre': 'clave', 'tipo': 'VARCHAR(10)', 'pk': True},
        {'nombre': 'nombre', 'tipo': 'VARCHAR(40)', 'no_nulo': True},
        {'nombre': 'linea', 'tipo': 'VARCHAR(15)', 'no_nulo': True},
        {'nombre': 'precio', 'tipo': 'DECIMAL(10,2)', 'check': E2},
        {'nombre': 'existencia', 'tipo': 'INT', 'default': E3},
    ])


def sentencia_3():
    """INSERT INTO productos VALUES ('BIS-35', 'Bisagra cazoleta 35 mm', 'Herrajes', 18.50, 400), ('COR-45', 'Corredera telescópica 45 cm', 'Herrajes', 145.00, 60), ('MDF-15', 'MDF 15 mm 1.22 x 2.44', 'Maderas', 689.00, 12), ('TRI-09', 'Triplay de pino 9 mm', 'Maderas', 455.00, 0), ('SEL-1L', 'Sellador para madera 1 L', 'Acabados', 210.00, 25);"""
    def E4(f, ctx=None):
        T6 = 'BIS-35'
        return T6
    def E5(f, ctx=None):
        T7 = 'Bisagra cazoleta 35 mm'
        return T7
    def E6(f, ctx=None):
        T8 = 'Herrajes'
        return T8
    def E7(f, ctx=None):
        T9 = 18.5
        return T9
    def E8(f, ctx=None):
        T10 = 400
        return T10
    rt.insertar('productos', None, [E4({}), E5({}), E6({}), E7({}), E8({})])
    def E9(f, ctx=None):
        T11 = 'COR-45'
        return T11
    def E10(f, ctx=None):
        T12 = 'Corredera telescópica 45 cm'
        return T12
    def E11(f, ctx=None):
        T13 = 'Herrajes'
        return T13
    def E12(f, ctx=None):
        T14 = 145.0
        return T14
    def E13(f, ctx=None):
        T15 = 60
        return T15
    rt.insertar('productos', None, [E9({}), E10({}), E11({}), E12({}), E13({})])
    def E14(f, ctx=None):
        T16 = 'MDF-15'
        return T16
    def E15(f, ctx=None):
        T17 = 'MDF 15 mm 1.22 x 2.44'
        return T17
    def E16(f, ctx=None):
        T18 = 'Maderas'
        return T18
    def E17(f, ctx=None):
        T19 = 689.0
        return T19
    def E18(f, ctx=None):
        T20 = 12
        return T20
    rt.insertar('productos', None, [E14({}), E15({}), E16({}), E17({}), E18({})])
    def E19(f, ctx=None):
        T21 = 'TRI-09'
        return T21
    def E20(f, ctx=None):
        T22 = 'Triplay de pino 9 mm'
        return T22
    def E21(f, ctx=None):
        T23 = 'Maderas'
        return T23
    def E22(f, ctx=None):
        T24 = 455.0
        return T24
    def E23(f, ctx=None):
        T25 = 0
        return T25
    rt.insertar('productos', None, [E19({}), E20({}), E21({}), E22({}), E23({})])
    def E24(f, ctx=None):
        T26 = 'SEL-1L'
        return T26
    def E25(f, ctx=None):
        T27 = 'Sellador para madera 1 L'
        return T27
    def E26(f, ctx=None):
        T28 = 'Acabados'
        return T28
    def E27(f, ctx=None):
        T29 = 210.0
        return T29
    def E28(f, ctx=None):
        T30 = 25
        return T30
    rt.insertar('productos', None, [E24({}), E25({}), E26({}), E27({}), E28({})])


def sentencia_4():
    """CREATE FUNCTION precio_final(precio DECIMAL(10,2), piezas INT) DECIMAL(10,2) BEGIN DECLARE descuento DECIMAL(4,2) = CASE WHEN piezas >= 100 THEN 0.15 WHEN piezas >= 10 THEN 0.05 ELSE 0 END; SELECT ROUND(precio * piezas * (1 - descuento) * (1 + iva), 2); END;"""
    def P1(*args):   # precio_final
        with rt.alcance_local(['precio', 'piezas'], args):
            def E29(f, ctx=None):
                T32 = rt.col(f, None, 'piezas')
                T33 = 100
                T34 = rt.mayor_igual(T32, T33)
                if T34 is True:
                    T35 = 0.15
                    T31 = T35
                else:
                    T36 = rt.col(f, None, 'piezas')
                    T37 = 10
                    T38 = rt.mayor_igual(T36, T37)
                    if T38 is True:
                        T39 = 0.05
                        T31 = T39
                    else:
                        T40 = 0
                        T31 = T40
                return T31
            rt.declarar('descuento', 'DECIMAL(4,2)', E29({}))
            R1 = [{}]
            def E30(f, ctx=None):
                T41 = rt.col(f, None, 'precio')
                T42 = rt.col(f, None, 'piezas')
                T43 = rt.mult(T41, T42)
                T44 = 1
                T45 = rt.col(f, None, 'descuento')
                T46 = rt.resta(T44, T45)
                T47 = rt.mult(T43, T46)
                T48 = 1
                T49 = rt.col(f, None, 'iva')
                T50 = rt.suma(T48, T49)
                T51 = rt.mult(T47, T50)
                T52 = 2
                T53 = rt.llamar('ROUND', [T51, T52])
                return T53
            R2 = rt.proyectar(R1, [('round', E30)])
            return rt.escalar(R2)
    rt.crear_procedimiento('precio_final', P1, 'FUNCTION')


def sentencia_5():
    """SELECT nombre, precio, precio_final(precio, 1) AS una_pieza, precio_final(precio, 10) AS diez_piezas, precio_final(precio, 100) AS cien_piezas FROM productos WHERE existencia > 0 ORDER BY precio DESC;"""
    R3 = rt.escanear('productos', 'productos')
    def E31(f, ctx=None):
        T54 = rt.col(f, None, 'existencia')
        T55 = 0
        T56 = rt.mayor(T54, T55)
        return T56
    R4 = rt.filtrar(R3, E31)
    def E32(f, ctx=None):
        T57 = rt.col(f, None, 'nombre')
        return T57
    def E33(f, ctx=None):
        T58 = rt.col(f, None, 'precio')
        return T58
    def E34(f, ctx=None):
        T59 = rt.col(f, None, 'precio')
        T60 = 1
        T61 = rt.llamar('PRECIO_FINAL', [T59, T60])
        return T61
    def E35(f, ctx=None):
        T62 = rt.col(f, None, 'precio')
        T63 = 10
        T64 = rt.llamar('PRECIO_FINAL', [T62, T63])
        return T64
    def E36(f, ctx=None):
        T65 = rt.col(f, None, 'precio')
        T66 = 100
        T67 = rt.llamar('PRECIO_FINAL', [T65, T66])
        return T67
    R5 = rt.proyectar(R4, [('nombre', E32), ('precio', E33), ('una_pieza', E34), ('diez_piezas', E35), ('cien_piezas', E36)])
    def E37(f, ctx=None):
        T68 = rt.col(f, None, 'precio')
        return T68
    R6 = rt.ordenar(R5, [(E37, True, None)])
    rt.mostrar(R6)


def sentencia_6():
    """SELECT linea, COUNT(*) AS productos, SUM(precio * existencia) AS valor_inventario, CASE WHEN SUM(existencia) = 0 THEN 'agotado' WHEN SUM(existencia) < 50 THEN 'surtir pronto' ELSE 'suficiente' END AS estado FROM productos GROUP BY linea ORDER BY valor_inventario DESC;"""
    R7 = rt.escanear('productos', 'productos')
    def E38(f, ctx=None):
        T69 = rt.col(f, None, 'linea')
        return T69
    R8 = rt.agrupar(R7, [E38])
    def E39(f, ctx=None):
        T70 = rt.col(f, None, 'linea')
        return T70
    def E40(f, ctx=None):
        T71 = rt.agregar('COUNT', rt.grupo(f), contar_todo=True)
        return T71
    def E42(f, ctx=None):
        T72 = rt.col(f, None, 'precio')
        T73 = rt.col(f, None, 'existencia')
        T74 = rt.mult(T72, T73)
        return T74
    def E41(f, ctx=None):
        T75 = rt.agregar('SUM', [E42(x, ctx) for x in rt.grupo(f)])
        return T75
    def E44(f, ctx=None):
        T77 = rt.col(f, None, 'existencia')
        return T77
    def E45(f, ctx=None):
        T82 = rt.col(f, None, 'existencia')
        return T82
    def E43(f, ctx=None):
        T78 = rt.agregar('SUM', [E44(x, ctx) for x in rt.grupo(f)])
        T79 = 0
        T80 = rt.igual(T78, T79)
        if T80 is True:
            T81 = 'agotado'
            T76 = T81
        else:
            T83 = rt.agregar('SUM', [E45(x, ctx) for x in rt.grupo(f)])
            T84 = 50
            T85 = rt.menor(T83, T84)
            if T85 is True:
                T86 = 'surtir pronto'
                T76 = T86
            else:
                T87 = 'suficiente'
                T76 = T87
        return T76
    R9 = rt.proyectar(R8, [('linea', E39), ('productos', E40), ('valor_inventario', E41), ('estado', E43)])
    def E46(f, ctx=None):
        T88 = rt.col(f, None, 'valor_inventario')
        return T88
    R10 = rt.ordenar(R9, [(E46, True, None)])
    rt.mostrar(R10)

SENTENCIAS = [
    (1, 2, 'DECLARE iva DECIMAL(4,2) = 0.16;', sentencia_1),
    (2, 4, 'CREATE TABLE productos ( clave VARCHAR(10) PRIMARY KEY, nombre VARC...', sentencia_2),
    (3, 12, "INSERT INTO productos VALUES ('BIS-35', 'Bisagra cazoleta 35 mm', '...", sentencia_3),
    (4, 20, 'CREATE FUNCTION precio_final(precio DECIMAL(10,2), piezas INT) DECI...', sentencia_4),
    (5, 27, 'SELECT nombre, precio, precio_final(precio, 1) AS una_pieza, precio...', sentencia_5),
    (6, 31, 'SELECT linea, COUNT(*) AS productos, SUM(precio * existencia) AS va...', sentencia_6),
]


if __name__ == "__main__":
    rt.ejecutar(SENTENCIAS)
