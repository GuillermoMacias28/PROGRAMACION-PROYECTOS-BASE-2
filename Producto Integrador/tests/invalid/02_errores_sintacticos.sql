-- =====================================================================
-- Errores SINTÁCTICOS: paréntesis no balanceados, falta de punto y coma,
-- palabras clave faltantes o mal ubicadas y separadores faltantes.
-- El parser reporta cada error y se recupera para seguir analizando.
-- =====================================================================

CREATE TABLE productos (id INT PRIMARY KEY, nombre VARCHAR(30), precio DECIMAL(8,2));

SELECT nombre FROM productos WHERE (precio > 100;             -- ESPERA PARSER
SELECT COUNT(*)) FROM productos;                              -- ESPERA PARSER
SELECT nombre FROM productos                                  -- ESPERA PARSER
SELECT id FROM productos WHERE precio < 50;
SELECT FROM productos WHERE precio > 5;                       -- ESPERA PARSER
UPDATE productos precio = 10 WHERE id = 1;                    -- ESPERA PARSER
INSERT INTO productos VALUES (1 'Martillo', 99.5);            -- ESPERA PARSER
DELETE productos WHERE id = 3;                                -- ESPERA PARSER
SELECT nombre FROM productos ORDER precio;                    -- ESPERA PARSER
CREATE TABLE ventas (id INT PRIMARY KEY nombre VARCHAR(20));  -- ESPERA PARSER
