-- Inventario de una tienda de herrajes y maderas
DECLARE iva DECIMAL(4,2) = 0.16;

CREATE TABLE productos (
    clave VARCHAR(10) PRIMARY KEY,
    nombre VARCHAR(40) NOT NULL,
    linea VARCHAR(15) NOT NULL,
    precio DECIMAL(10,2) CHECK (precio > 0),
    existencia INT DEFAULT 0
);

INSERT INTO productos VALUES
    ('BIS-35', 'Bisagra cazoleta 35 mm', 'Herrajes', 18.50, 400),
    ('COR-45', 'Corredera telescópica 45 cm', 'Herrajes', 145.00, 60),
    ('MDF-15', 'MDF 15 mm 1.22 x 2.44', 'Maderas', 689.00, 12),
    ('TRI-09', 'Triplay de pino 9 mm', 'Maderas', 455.00, 0),
    ('SEL-1L', 'Sellador para madera 1 L', 'Acabados', 210.00, 25);

-- Precio final con descuento por volumen (CASE anidado) e IVA (variable global)
CREATE FUNCTION precio_final(precio DECIMAL(10,2), piezas INT) DECIMAL(10,2) BEGIN
    DECLARE descuento DECIMAL(4,2) = CASE WHEN piezas >= 100 THEN 0.15
                                          WHEN piezas >= 10 THEN 0.05
                                          ELSE 0 END;
    SELECT ROUND(precio * piezas * (1 - descuento) * (1 + iva), 2);
END;

SELECT nombre, precio, precio_final(precio, 1) AS una_pieza,
       precio_final(precio, 10) AS diez_piezas, precio_final(precio, 100) AS cien_piezas
FROM productos WHERE existencia > 0 ORDER BY precio DESC;

SELECT linea, COUNT(*) AS productos, SUM(precio * existencia) AS valor_inventario,
       CASE WHEN SUM(existencia) = 0 THEN 'agotado'
            WHEN SUM(existencia) < 50 THEN 'surtir pronto'
            ELSE 'suficiente' END AS estado
FROM productos GROUP BY linea ORDER BY valor_inventario DESC;
