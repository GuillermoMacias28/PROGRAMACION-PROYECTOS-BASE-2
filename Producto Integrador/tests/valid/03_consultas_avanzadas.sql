-- =====================================================================
-- Consultas avanzadas
--   JOIN (INNER, LEFT, RIGHT, FULL, CROSS), GROUP BY / HAVING,
--   UNION / INTERSECT / EXCEPT, DISTINCT, TOP, LIMIT / OFFSET / FETCH,
--   BETWEEN, LIKE, IN, IS NULL, CTE (WITH), tabla derivada,
--   EXISTS, subconsulta escalar y funciones de ventana
-- =====================================================================

CREATE TABLE categorias (id INT PRIMARY KEY, nombre VARCHAR(20) NOT NULL);

CREATE TABLE productos (
    id INT PRIMARY KEY,
    nombre VARCHAR(30) NOT NULL,
    precio DECIMAL(8,2),
    existencia INT DEFAULT 0,
    categoria_id INT REFERENCES categorias(id)
);

INSERT INTO categorias VALUES (1, 'Herrajes'), (2, 'Maderas'), (3, 'Pinturas'), (4, 'Herramientas');

INSERT INTO productos VALUES
    (1, 'Bisagra cazoleta', 35.5, 120, 1),
    (2, 'Corredera 45 cm', 180, 40, 1),
    (3, 'MDF 15 mm', 650, 25, 2),
    (4, 'Triplay pino', 520, 0, 2),
    (5, 'Sellador', 310, 18, 3),
    (6, 'Laca transparente', 455, NULL, 3),
    (7, 'Jaladera acero', 62, 300, NULL);

-- Expresiones: BETWEEN, LIKE, IN, IS NULL, CASE con base y funciones escalares
SELECT id, UPPER(nombre) AS nombre, precio * 1.16 AS con_iva,
       CASE categoria_id WHEN 1 THEN 'Herraje' WHEN 2 THEN 'Madera' ELSE 'Otro' END AS tipo
FROM productos
WHERE precio BETWEEN 50 AND 600 AND nombre NOT LIKE 'Lac%'
ORDER BY precio DESC;

SELECT nombre, existencia FROM productos WHERE existencia IS NULL OR existencia IN (0, 18);

-- LEFT JOIN + GROUP BY + HAVING + COALESCE
SELECT c.nombre AS categoria, COUNT(p.id) AS productos,
       COALESCE(SUM(p.precio * p.existencia), 0) AS valor_inventario
FROM categorias AS c
LEFT JOIN productos AS p ON p.categoria_id = c.id
GROUP BY c.nombre
HAVING COUNT(p.id) >= 0
ORDER BY valor_inventario DESC;

-- RIGHT, FULL y CROSS JOIN
SELECT p.nombre, c.nombre AS categoria FROM categorias AS c
RIGHT JOIN productos AS p ON p.categoria_id = c.id WHERE c.id IS NULL;
SELECT c.nombre AS categoria, p.nombre AS producto FROM categorias AS c
FULL OUTER JOIN productos AS p ON p.categoria_id = c.id
WHERE p.id IS NULL OR c.id IS NULL;
SELECT COUNT(*) AS combinaciones FROM categorias CROSS JOIN productos;

-- Operaciones de conjuntos
SELECT categoria_id FROM productos WHERE precio > 300
INTERSECT
SELECT id FROM categorias WHERE nombre LIKE 'M%';
SELECT id FROM categorias EXCEPT SELECT categoria_id FROM productos;
SELECT nombre FROM categorias UNION SELECT nombre FROM productos WHERE precio > 500
ORDER BY nombre LIMIT 4 OFFSET 1;

SELECT DISTINCT categoria_id FROM productos;
SELECT TOP 2 nombre, precio FROM productos ORDER BY precio DESC;
SELECT nombre FROM productos ORDER BY id OFFSET 5 ROWS FETCH NEXT 2 ROWS ONLY;

-- CTE, tabla derivada, EXISTS y subconsulta escalar
WITH caros(nombre, precio) AS (SELECT nombre, precio FROM productos WHERE precio > 400)
SELECT nombre, precio, (SELECT MAX(precio) FROM productos) AS precio_maximo FROM caros;

SELECT t.categoria_id, t.total
FROM (SELECT categoria_id, COUNT(*) AS total FROM productos GROUP BY categoria_id) AS t
WHERE t.total > 1;

SELECT c.nombre FROM categorias AS c
WHERE EXISTS (SELECT p.id FROM productos AS p WHERE p.categoria_id = c.id AND p.existencia > 100);

-- Funciones de ventana
SELECT nombre, categoria_id, precio,
       ROW_NUMBER() OVER (PARTITION BY categoria_id ORDER BY precio DESC) AS lugar,
       SUM(precio) OVER (ORDER BY id) AS acumulado
FROM productos
WHERE categoria_id IS NOT NULL
ORDER BY categoria_id, lugar;
