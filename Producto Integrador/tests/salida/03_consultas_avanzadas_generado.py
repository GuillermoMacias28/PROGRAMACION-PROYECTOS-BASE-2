"""
Código Python generado automáticamente por el transpilador SQL -> Python
Archivo fuente: 03_consultas_avanzadas.sql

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
    """CREATE TABLE categorias (id INT PRIMARY KEY, nombre VARCHAR(20) NOT NULL);"""
    rt.crear_tabla('categorias', [
        {'nombre': 'id', 'tipo': 'INT', 'pk': True},
        {'nombre': 'nombre', 'tipo': 'VARCHAR(20)', 'no_nulo': True},
    ])


def sentencia_2():
    """CREATE TABLE productos ( id INT PRIMARY KEY, nombre VARCHAR(30) NOT NULL, precio DECIMAL(8,2), existencia INT DEFAULT 0, categoria_id INT REFERENCES categorias(id) );"""
    def E1(f, ctx=None):
        T1 = 0
        return T1
    rt.crear_tabla('productos', [
        {'nombre': 'id', 'tipo': 'INT', 'pk': True},
        {'nombre': 'nombre', 'tipo': 'VARCHAR(30)', 'no_nulo': True},
        {'nombre': 'precio', 'tipo': 'DECIMAL(8,2)'},
        {'nombre': 'existencia', 'tipo': 'INT', 'default': E1},
        {'nombre': 'categoria_id', 'tipo': 'INT', 'referencia': ('categorias', 'id')},
    ])


def sentencia_3():
    """INSERT INTO categorias VALUES (1, 'Herrajes'), (2, 'Maderas'), (3, 'Pinturas'), (4, 'Herramientas');"""
    def E2(f, ctx=None):
        T2 = 1
        return T2
    def E3(f, ctx=None):
        T3 = 'Herrajes'
        return T3
    rt.insertar('categorias', None, [E2({}), E3({})])
    def E4(f, ctx=None):
        T4 = 2
        return T4
    def E5(f, ctx=None):
        T5 = 'Maderas'
        return T5
    rt.insertar('categorias', None, [E4({}), E5({})])
    def E6(f, ctx=None):
        T6 = 3
        return T6
    def E7(f, ctx=None):
        T7 = 'Pinturas'
        return T7
    rt.insertar('categorias', None, [E6({}), E7({})])
    def E8(f, ctx=None):
        T8 = 4
        return T8
    def E9(f, ctx=None):
        T9 = 'Herramientas'
        return T9
    rt.insertar('categorias', None, [E8({}), E9({})])


def sentencia_4():
    """INSERT INTO productos VALUES (1, 'Bisagra cazoleta', 35.5, 120, 1), (2, 'Corredera 45 cm', 180, 40, 1), (3, 'MDF 15 mm', 650, 25, 2), (4, 'Triplay pino', 520, 0, 2), (5, 'Sellador', 310, 18, 3), (6, 'Laca transparente', 455, NULL, 3), (7, 'Jaladera acero', 62, 300, NULL);"""
    def E10(f, ctx=None):
        T10 = 1
        return T10
    def E11(f, ctx=None):
        T11 = 'Bisagra cazoleta'
        return T11
    def E12(f, ctx=None):
        T12 = 35.5
        return T12
    def E13(f, ctx=None):
        T13 = 120
        return T13
    def E14(f, ctx=None):
        T14 = 1
        return T14
    rt.insertar('productos', None, [E10({}), E11({}), E12({}), E13({}), E14({})])
    def E15(f, ctx=None):
        T15 = 2
        return T15
    def E16(f, ctx=None):
        T16 = 'Corredera 45 cm'
        return T16
    def E17(f, ctx=None):
        T17 = 180
        return T17
    def E18(f, ctx=None):
        T18 = 40
        return T18
    def E19(f, ctx=None):
        T19 = 1
        return T19
    rt.insertar('productos', None, [E15({}), E16({}), E17({}), E18({}), E19({})])
    def E20(f, ctx=None):
        T20 = 3
        return T20
    def E21(f, ctx=None):
        T21 = 'MDF 15 mm'
        return T21
    def E22(f, ctx=None):
        T22 = 650
        return T22
    def E23(f, ctx=None):
        T23 = 25
        return T23
    def E24(f, ctx=None):
        T24 = 2
        return T24
    rt.insertar('productos', None, [E20({}), E21({}), E22({}), E23({}), E24({})])
    def E25(f, ctx=None):
        T25 = 4
        return T25
    def E26(f, ctx=None):
        T26 = 'Triplay pino'
        return T26
    def E27(f, ctx=None):
        T27 = 520
        return T27
    def E28(f, ctx=None):
        T28 = 0
        return T28
    def E29(f, ctx=None):
        T29 = 2
        return T29
    rt.insertar('productos', None, [E25({}), E26({}), E27({}), E28({}), E29({})])
    def E30(f, ctx=None):
        T30 = 5
        return T30
    def E31(f, ctx=None):
        T31 = 'Sellador'
        return T31
    def E32(f, ctx=None):
        T32 = 310
        return T32
    def E33(f, ctx=None):
        T33 = 18
        return T33
    def E34(f, ctx=None):
        T34 = 3
        return T34
    rt.insertar('productos', None, [E30({}), E31({}), E32({}), E33({}), E34({})])
    def E35(f, ctx=None):
        T35 = 6
        return T35
    def E36(f, ctx=None):
        T36 = 'Laca transparente'
        return T36
    def E37(f, ctx=None):
        T37 = 455
        return T37
    def E38(f, ctx=None):
        T38 = None
        return T38
    def E39(f, ctx=None):
        T39 = 3
        return T39
    rt.insertar('productos', None, [E35({}), E36({}), E37({}), E38({}), E39({})])
    def E40(f, ctx=None):
        T40 = 7
        return T40
    def E41(f, ctx=None):
        T41 = 'Jaladera acero'
        return T41
    def E42(f, ctx=None):
        T42 = 62
        return T42
    def E43(f, ctx=None):
        T43 = 300
        return T43
    def E44(f, ctx=None):
        T44 = None
        return T44
    rt.insertar('productos', None, [E40({}), E41({}), E42({}), E43({}), E44({})])


def sentencia_5():
    """SELECT id, UPPER(nombre) AS nombre, precio * 1.16 AS con_iva, CASE categoria_id WHEN 1 THEN 'Herraje' WHEN 2 THEN 'Madera' ELSE 'Otro' END AS tipo FROM productos WHERE precio BETWEEN 50 AND 600 AND nombre NOT LIKE 'Lac%' ORDER BY precio DESC;"""
    R1 = rt.escanear('productos', 'productos')
    def E45(f, ctx=None):
        T45 = rt.col(f, None, 'precio')
        T46 = 50
        T47 = 600
        T48 = rt.mayor_igual(T45, T46)
        T49 = rt.menor_igual(T45, T47)
        T50 = rt.y(T48, T49)
        T51 = rt.col(f, None, 'nombre')
        T52 = 'Lac%'
        T53 = rt.como(T51, T52)
        T54 = rt.no(T53)
        T55 = rt.y(T50, T54)
        return T55
    R2 = rt.filtrar(R1, E45)
    def E46(f, ctx=None):
        T56 = rt.col(f, None, 'id')
        return T56
    def E47(f, ctx=None):
        T57 = rt.col(f, None, 'nombre')
        T58 = rt.llamar('UPPER', [T57])
        return T58
    def E48(f, ctx=None):
        T59 = rt.col(f, None, 'precio')
        T60 = 1.16
        T61 = rt.mult(T59, T60)
        return T61
    def E49(f, ctx=None):
        T62 = rt.col(f, None, 'categoria_id')
        T64 = 1
        T65 = rt.igual(T62, T64)
        if T65 is True:
            T66 = 'Herraje'
            T63 = T66
        else:
            T67 = 2
            T68 = rt.igual(T62, T67)
            if T68 is True:
                T69 = 'Madera'
                T63 = T69
            else:
                T70 = 'Otro'
                T63 = T70
        return T63
    R3 = rt.proyectar(R2, [('id', E46), ('nombre', E47), ('con_iva', E48), ('tipo', E49)])
    def E50(f, ctx=None):
        T71 = rt.col(f, None, 'precio')
        return T71
    R4 = rt.ordenar(R3, [(E50, True, None)])
    rt.mostrar(R4)


def sentencia_6():
    """SELECT nombre, existencia FROM productos WHERE existencia IS NULL OR existencia IN (0, 18);"""
    R5 = rt.escanear('productos', 'productos')
    def E51(f, ctx=None):
        T72 = rt.col(f, None, 'existencia')
        T73 = rt.es_nulo(T72)
        T74 = rt.col(f, None, 'existencia')
        T75 = 0
        T76 = 18
        T77 = rt.en_lista(T74, [T75, T76])
        T78 = rt.o(T73, T77)
        return T78
    R6 = rt.filtrar(R5, E51)
    def E52(f, ctx=None):
        T79 = rt.col(f, None, 'nombre')
        return T79
    def E53(f, ctx=None):
        T80 = rt.col(f, None, 'existencia')
        return T80
    R7 = rt.proyectar(R6, [('nombre', E52), ('existencia', E53)])
    rt.mostrar(R7)


def sentencia_7():
    """SELECT c.nombre AS categoria, COUNT(p.id) AS productos, COALESCE(SUM(p.precio * p.existencia), 0) AS valor_inventario FROM categorias AS c LEFT JOIN productos AS p ON p.categoria_id = c.id GROUP BY c.nombre HAVING COUNT(p.id) >= 0 ORDER BY valor_inventario DESC;"""
    R8 = rt.escanear('categorias', 'c')
    R9 = rt.escanear('productos', 'p')
    def E54(f, ctx=None):
        T81 = rt.col(f, 'p', 'categoria_id')
        T82 = rt.col(f, 'c', 'id')
        T83 = rt.igual(T81, T82)
        return T83
    R10 = rt.unir('LEFT', R8, R9, E54)
    def E55(f, ctx=None):
        T84 = rt.col(f, 'c', 'nombre')
        return T84
    R11 = rt.agrupar(R10, [E55])
    def E57(f, ctx=None):
        T85 = rt.col(f, 'p', 'id')
        return T85
    def E56(f, ctx=None):
        T86 = rt.agregar('COUNT', [E57(x, ctx) for x in rt.grupo(f)])
        T87 = 0
        T88 = rt.mayor_igual(T86, T87)
        return T88
    R12 = rt.filtrar(R11, E56)
    def E58(f, ctx=None):
        T89 = rt.col(f, 'c', 'nombre')
        return T89
    def E60(f, ctx=None):
        T90 = rt.col(f, 'p', 'id')
        return T90
    def E59(f, ctx=None):
        T91 = rt.agregar('COUNT', [E60(x, ctx) for x in rt.grupo(f)])
        return T91
    def E62(f, ctx=None):
        T92 = rt.col(f, 'p', 'precio')
        T93 = rt.col(f, 'p', 'existencia')
        T94 = rt.mult(T92, T93)
        return T94
    def E61(f, ctx=None):
        T95 = rt.agregar('SUM', [E62(x, ctx) for x in rt.grupo(f)])
        T96 = 0
        T97 = rt.llamar('COALESCE', [T95, T96])
        return T97
    R13 = rt.proyectar(R12, [('categoria', E58), ('productos', E59), ('valor_inventario', E61)])
    def E63(f, ctx=None):
        T98 = rt.col(f, None, 'valor_inventario')
        return T98
    R14 = rt.ordenar(R13, [(E63, True, None)])
    rt.mostrar(R14)


def sentencia_8():
    """SELECT p.nombre, c.nombre AS categoria FROM categorias AS c RIGHT JOIN productos AS p ON p.categoria_id = c.id WHERE c.id IS NULL;"""
    R15 = rt.escanear('categorias', 'c')
    R16 = rt.escanear('productos', 'p')
    def E64(f, ctx=None):
        T99 = rt.col(f, 'p', 'categoria_id')
        T100 = rt.col(f, 'c', 'id')
        T101 = rt.igual(T99, T100)
        return T101
    R17 = rt.unir('RIGHT', R15, R16, E64)
    def E65(f, ctx=None):
        T102 = rt.col(f, 'c', 'id')
        T103 = rt.es_nulo(T102)
        return T103
    R18 = rt.filtrar(R17, E65)
    def E66(f, ctx=None):
        T104 = rt.col(f, 'p', 'nombre')
        return T104
    def E67(f, ctx=None):
        T105 = rt.col(f, 'c', 'nombre')
        return T105
    R19 = rt.proyectar(R18, [('nombre', E66), ('categoria', E67)])
    rt.mostrar(R19)


def sentencia_9():
    """SELECT c.nombre AS categoria, p.nombre AS producto FROM categorias AS c FULL OUTER JOIN productos AS p ON p.categoria_id = c.id WHERE p.id IS NULL OR c.id IS NULL;"""
    R20 = rt.escanear('categorias', 'c')
    R21 = rt.escanear('productos', 'p')
    def E68(f, ctx=None):
        T106 = rt.col(f, 'p', 'categoria_id')
        T107 = rt.col(f, 'c', 'id')
        T108 = rt.igual(T106, T107)
        return T108
    R22 = rt.unir('FULL', R20, R21, E68)
    def E69(f, ctx=None):
        T109 = rt.col(f, 'p', 'id')
        T110 = rt.es_nulo(T109)
        T111 = rt.col(f, 'c', 'id')
        T112 = rt.es_nulo(T111)
        T113 = rt.o(T110, T112)
        return T113
    R23 = rt.filtrar(R22, E69)
    def E70(f, ctx=None):
        T114 = rt.col(f, 'c', 'nombre')
        return T114
    def E71(f, ctx=None):
        T115 = rt.col(f, 'p', 'nombre')
        return T115
    R24 = rt.proyectar(R23, [('categoria', E70), ('producto', E71)])
    rt.mostrar(R24)


def sentencia_10():
    """SELECT COUNT(*) AS combinaciones FROM categorias CROSS JOIN productos;"""
    R25 = rt.escanear('categorias', 'categorias')
    R26 = rt.escanear('productos', 'productos')
    R27 = rt.unir('CROSS', R25, R26, None)
    R28 = rt.agrupar(R27, [])
    def E72(f, ctx=None):
        T116 = rt.agregar('COUNT', rt.grupo(f), contar_todo=True)
        return T116
    R29 = rt.proyectar(R28, [('combinaciones', E72)])
    rt.mostrar(R29)


def sentencia_11():
    """SELECT categoria_id FROM productos WHERE precio > 300 INTERSECT SELECT id FROM categorias WHERE nombre LIKE 'M%';"""
    R30 = rt.escanear('productos', 'productos')
    def E73(f, ctx=None):
        T117 = rt.col(f, None, 'precio')
        T118 = 300
        T119 = rt.mayor(T117, T118)
        return T119
    R31 = rt.filtrar(R30, E73)
    def E74(f, ctx=None):
        T120 = rt.col(f, None, 'categoria_id')
        return T120
    R32 = rt.proyectar(R31, [('categoria_id', E74)])
    R33 = rt.escanear('categorias', 'categorias')
    def E75(f, ctx=None):
        T121 = rt.col(f, None, 'nombre')
        T122 = 'M%'
        T123 = rt.como(T121, T122)
        return T123
    R34 = rt.filtrar(R33, E75)
    def E76(f, ctx=None):
        T124 = rt.col(f, None, 'id')
        return T124
    R35 = rt.proyectar(R34, [('id', E76)])
    R36 = rt.conjunto('INTERSECT', R32, R35)
    rt.mostrar(R36)


def sentencia_12():
    """SELECT id FROM categorias EXCEPT SELECT categoria_id FROM productos;"""
    R37 = rt.escanear('categorias', 'categorias')
    def E77(f, ctx=None):
        T125 = rt.col(f, None, 'id')
        return T125
    R38 = rt.proyectar(R37, [('id', E77)])
    R39 = rt.escanear('productos', 'productos')
    def E78(f, ctx=None):
        T126 = rt.col(f, None, 'categoria_id')
        return T126
    R40 = rt.proyectar(R39, [('categoria_id', E78)])
    R41 = rt.conjunto('EXCEPT', R38, R40)
    rt.mostrar(R41)


def sentencia_13():
    """SELECT nombre FROM categorias UNION SELECT nombre FROM productos WHERE precio > 500 ORDER BY nombre LIMIT 4 OFFSET 1;"""
    R42 = rt.escanear('categorias', 'categorias')
    def E79(f, ctx=None):
        T127 = rt.col(f, None, 'nombre')
        return T127
    R43 = rt.proyectar(R42, [('nombre', E79)])
    R44 = rt.escanear('productos', 'productos')
    def E80(f, ctx=None):
        T128 = rt.col(f, None, 'precio')
        T129 = 500
        T130 = rt.mayor(T128, T129)
        return T130
    R45 = rt.filtrar(R44, E80)
    def E81(f, ctx=None):
        T131 = rt.col(f, None, 'nombre')
        return T131
    R46 = rt.proyectar(R45, [('nombre', E81)])
    R47 = rt.conjunto('UNION', R43, R46)
    def E82(f, ctx=None):
        T132 = rt.col(f, None, 'nombre')
        return T132
    R48 = rt.ordenar(R47, [(E82, False, None)])
    R49 = rt.limitar(R48, 4, 1)
    rt.mostrar(R49)


def sentencia_14():
    """SELECT DISTINCT categoria_id FROM productos;"""
    R50 = rt.escanear('productos', 'productos')
    def E83(f, ctx=None):
        T133 = rt.col(f, None, 'categoria_id')
        return T133
    R51 = rt.proyectar(R50, [('categoria_id', E83)])
    R52 = rt.distinto(R51)
    rt.mostrar(R52)


def sentencia_15():
    """SELECT TOP 2 nombre, precio FROM productos ORDER BY precio DESC;"""
    R53 = rt.escanear('productos', 'productos')
    def E84(f, ctx=None):
        T134 = rt.col(f, None, 'nombre')
        return T134
    def E85(f, ctx=None):
        T135 = rt.col(f, None, 'precio')
        return T135
    R54 = rt.proyectar(R53, [('nombre', E84), ('precio', E85)])
    def E86(f, ctx=None):
        T136 = rt.col(f, None, 'precio')
        return T136
    R55 = rt.ordenar(R54, [(E86, True, None)])
    R56 = rt.limitar(R55, 2, 0)
    rt.mostrar(R56)


def sentencia_16():
    """SELECT nombre FROM productos ORDER BY id OFFSET 5 ROWS FETCH NEXT 2 ROWS ONLY;"""
    R57 = rt.escanear('productos', 'productos')
    def E87(f, ctx=None):
        T137 = rt.col(f, None, 'nombre')
        return T137
    R58 = rt.proyectar(R57, [('nombre', E87)])
    def E88(f, ctx=None):
        T138 = rt.col(f, None, 'id')
        return T138
    R59 = rt.ordenar(R58, [(E88, False, None)])
    R60 = rt.limitar(R59, 2, 5)
    rt.mostrar(R60)


def sentencia_17():
    """WITH caros(nombre, precio) AS (SELECT nombre, precio FROM productos WHERE precio > 400) SELECT nombre, precio, (SELECT MAX(precio) FROM productos) AS precio_maximo FROM caros;"""
    R61 = rt.escanear('productos', 'productos')
    def E89(f, ctx=None):
        T139 = rt.col(f, None, 'precio')
        T140 = 400
        T141 = rt.mayor(T139, T140)
        return T141
    R62 = rt.filtrar(R61, E89)
    def E90(f, ctx=None):
        T142 = rt.col(f, None, 'nombre')
        return T142
    def E91(f, ctx=None):
        T143 = rt.col(f, None, 'precio')
        return T143
    R63 = rt.proyectar(R62, [('nombre', E90), ('precio', E91)])
    R64 = rt.renombrar_columnas(R63, ['nombre', 'precio'])
    rt.CTES['caros'] = R64
    R65 = rt.escanear('caros', 'caros')
    def E92(f, ctx=None):
        T144 = rt.col(f, None, 'nombre')
        return T144
    def E93(f, ctx=None):
        T145 = rt.col(f, None, 'precio')
        return T145
    def S1(exterior):   # subconsulta
        with rt.fila_exterior(exterior):
            R66 = rt.escanear('productos', 'productos')
            R67 = rt.agrupar(R66, [])
            def E96(f, ctx=None):
                T146 = rt.col(f, None, 'precio')
                return T146
            def E95(f, ctx=None):
                T147 = rt.agregar('MAX', [E96(x, ctx) for x in rt.grupo(f)])
                return T147
            R68 = rt.proyectar(R67, [('max', E95)])
            return R68
    def E94(f, ctx=None):
        T148 = rt.escalar(S1(f))
        return T148
    R69 = rt.proyectar(R65, [('nombre', E92), ('precio', E93), ('precio_maximo', E94)])
    rt.mostrar(R69)


def sentencia_18():
    """SELECT t.categoria_id, t.total FROM (SELECT categoria_id, COUNT(*) AS total FROM productos GROUP BY categoria_id) AS t WHERE t.total > 1;"""
    R70 = rt.escanear('productos', 'productos')
    def E97(f, ctx=None):
        T149 = rt.col(f, None, 'categoria_id')
        return T149
    R71 = rt.agrupar(R70, [E97])
    def E98(f, ctx=None):
        T150 = rt.col(f, None, 'categoria_id')
        return T150
    def E99(f, ctx=None):
        T151 = rt.agregar('COUNT', rt.grupo(f), contar_todo=True)
        return T151
    R72 = rt.proyectar(R71, [('categoria_id', E98), ('total', E99)])
    R73 = rt.alias(R72, 't')
    def E100(f, ctx=None):
        T152 = rt.col(f, 't', 'total')
        T153 = 1
        T154 = rt.mayor(T152, T153)
        return T154
    R74 = rt.filtrar(R73, E100)
    def E101(f, ctx=None):
        T155 = rt.col(f, 't', 'categoria_id')
        return T155
    def E102(f, ctx=None):
        T156 = rt.col(f, 't', 'total')
        return T156
    R75 = rt.proyectar(R74, [('categoria_id', E101), ('total', E102)])
    rt.mostrar(R75)


def sentencia_19():
    """SELECT c.nombre FROM categorias AS c WHERE EXISTS (SELECT p.id FROM productos AS p WHERE p.categoria_id = c.id AND p.existencia > 100);"""
    R76 = rt.escanear('categorias', 'c')
    def S2(exterior):   # subconsulta
        with rt.fila_exterior(exterior):
            R77 = rt.escanear('productos', 'p')
            def E104(f, ctx=None):
                T157 = rt.col(f, 'p', 'categoria_id')
                T158 = rt.col(f, 'c', 'id')
                T159 = rt.igual(T157, T158)
                T160 = rt.col(f, 'p', 'existencia')
                T161 = 100
                T162 = rt.mayor(T160, T161)
                T163 = rt.y(T159, T162)
                return T163
            R78 = rt.filtrar(R77, E104)
            def E105(f, ctx=None):
                T164 = rt.col(f, 'p', 'id')
                return T164
            R79 = rt.proyectar(R78, [('id', E105)])
            return R79
    def E103(f, ctx=None):
        T165 = rt.existe(S2(f))
        return T165
    R80 = rt.filtrar(R76, E103)
    def E106(f, ctx=None):
        T166 = rt.col(f, 'c', 'nombre')
        return T166
    R81 = rt.proyectar(R80, [('nombre', E106)])
    rt.mostrar(R81)


def sentencia_20():
    """SELECT nombre, categoria_id, precio, ROW_NUMBER() OVER (PARTITION BY categoria_id ORDER BY precio DESC) AS lugar, SUM(precio) OVER (ORDER BY id) AS acumulado FROM productos WHERE categoria_id IS NOT NULL ORDER BY categoria_id, lugar;"""
    R82 = rt.escanear('productos', 'productos')
    def E107(f, ctx=None):
        T167 = rt.col(f, None, 'categoria_id')
        T168 = rt.no_es_nulo(T167)
        return T168
    R83 = rt.filtrar(R82, E107)
    def E108(f, ctx=None):
        T169 = rt.col(f, None, 'nombre')
        return T169
    def E109(f, ctx=None):
        T170 = rt.col(f, None, 'categoria_id')
        return T170
    def E110(f, ctx=None):
        T171 = rt.col(f, None, 'precio')
        return T171
    def E112(f, ctx=None):
        T172 = rt.col(f, None, 'categoria_id')
        return T172
    def E113(f, ctx=None):
        T173 = rt.col(f, None, 'precio')
        return T173
    def E111(f, ctx=None):
        T174 = rt.ventana('ROW_NUMBER', f, ctx, None, [E112], [(E113, True, None)])
        return T174
    def E115(f, ctx=None):
        T175 = rt.col(f, None, 'precio')
        return T175
    def E116(f, ctx=None):
        T176 = rt.col(f, None, 'id')
        return T176
    def E114(f, ctx=None):
        T177 = rt.ventana('SUM', f, ctx, E115, [], [(E116, False, None)])
        return T177
    R84 = rt.proyectar(R83, [('nombre', E108), ('categoria_id', E109), ('precio', E110), ('lugar', E111), ('acumulado', E114)])
    def E117(f, ctx=None):
        T178 = rt.col(f, None, 'categoria_id')
        return T178
    def E118(f, ctx=None):
        T179 = rt.col(f, None, 'lugar')
        return T179
    R85 = rt.ordenar(R84, [(E117, False, None), (E118, False, None)])
    rt.mostrar(R85)

SENTENCIAS = [
    (1, 9, 'CREATE TABLE categorias (id INT PRIMARY KEY, nombre VARCHAR(20) NOT...', sentencia_1),
    (2, 11, 'CREATE TABLE productos ( id INT PRIMARY KEY, nombre VARCHAR(30) NOT...', sentencia_2),
    (3, 19, "INSERT INTO categorias VALUES (1, 'Herrajes'), (2, 'Maderas'), (3, ...", sentencia_3),
    (4, 21, "INSERT INTO productos VALUES (1, 'Bisagra cazoleta', 35.5, 120, 1),...", sentencia_4),
    (5, 31, 'SELECT id, UPPER(nombre) AS nombre, precio * 1.16 AS con_iva, CASE ...', sentencia_5),
    (6, 37, 'SELECT nombre, existencia FROM productos WHERE existencia IS NULL O...', sentencia_6),
    (7, 40, 'SELECT c.nombre AS categoria, COUNT(p.id) AS productos, COALESCE(SU...', sentencia_7),
    (8, 49, 'SELECT p.nombre, c.nombre AS categoria FROM categorias AS c RIGHT J...', sentencia_8),
    (9, 51, 'SELECT c.nombre AS categoria, p.nombre AS producto FROM categorias ...', sentencia_9),
    (10, 54, 'SELECT COUNT(*) AS combinaciones FROM categorias CROSS JOIN productos;', sentencia_10),
    (11, 57, 'SELECT categoria_id FROM productos WHERE precio > 300 INTERSECT SEL...', sentencia_11),
    (12, 60, 'SELECT id FROM categorias EXCEPT SELECT categoria_id FROM productos;', sentencia_12),
    (13, 61, 'SELECT nombre FROM categorias UNION SELECT nombre FROM productos WH...', sentencia_13),
    (14, 64, 'SELECT DISTINCT categoria_id FROM productos;', sentencia_14),
    (15, 65, 'SELECT TOP 2 nombre, precio FROM productos ORDER BY precio DESC;', sentencia_15),
    (16, 66, 'SELECT nombre FROM productos ORDER BY id OFFSET 5 ROWS FETCH NEXT 2...', sentencia_16),
    (17, 69, 'WITH caros(nombre, precio) AS (SELECT nombre, precio FROM productos...', sentencia_17),
    (18, 72, 'SELECT t.categoria_id, t.total FROM (SELECT categoria_id, COUNT(*) ...', sentencia_18),
    (19, 76, 'SELECT c.nombre FROM categorias AS c WHERE EXISTS (SELECT p.id FROM...', sentencia_19),
    (20, 80, 'SELECT nombre, categoria_id, precio, ROW_NUMBER() OVER (PARTITION B...', sentencia_20),
]


if __name__ == "__main__":
    rt.ejecutar(SENTENCIAS)
