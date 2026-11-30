-- =====================================================================
-- Errores de TIPO: operaciones entre tipos incompatibles y retorno
-- de tipo incorrecto
-- =====================================================================

CREATE TABLE productos (id INT PRIMARY KEY, nombre VARCHAR(20) NOT NULL, precio DECIMAL(8,2), activo BOOLEAN);
DECLARE texto VARCHAR(10) = 'hola';

CREATE FUNCTION etiqueta(n INT) INT BEGIN                     
    SELECT 'producto ' || n;                                  -- ESPERA SEMANTICO
END;

SELECT texto + 5 AS resultado;                                -- ESPERA SEMANTICO
SELECT nombre * 2 FROM productos;                             -- ESPERA SEMANTICO
SELECT id FROM productos WHERE nombre > 100;                  -- ESPERA SEMANTICO
SELECT id FROM productos WHERE precio;                        -- ESPERA SEMANTICO
SELECT id FROM productos WHERE activo AND precio;             -- ESPERA SEMANTICO
INSERT INTO productos VALUES (1, 'Lija', 'barato', TRUE);     -- ESPERA SEMANTICO
INSERT INTO productos VALUES (2, 'Pegamento de contacto industrial', 10, TRUE);  -- ESPERA SEMANTICO
UPDATE productos SET precio = 'caro' WHERE id = 1;            -- ESPERA SEMANTICO
DECLARE cantidad INT = 'diez';                                -- ESPERA SEMANTICO
SELECT CASE WHEN precio > 10 THEN 'caro' ELSE 0 END AS tipo FROM productos;  -- ESPERA SEMANTICO
SELECT SUM(nombre) AS total FROM productos;                   -- ESPERA SEMANTICO
SELECT UPPER(precio) AS p FROM productos;                     -- ESPERA SEMANTICO
SELECT etiqueta('cinco') AS e;                                -- ESPERA SEMANTICO
SELECT id FROM productos WHERE nombre LIKE 5;                 -- ESPERA SEMANTICO
