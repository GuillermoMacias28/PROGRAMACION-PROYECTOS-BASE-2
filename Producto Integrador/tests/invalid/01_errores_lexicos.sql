-- =====================================================================
-- Errores LÉXICOS: símbolos que no pertenecen al lenguaje
-- Cada línea marcada con "ESPERA" debe producir el error indicado.
-- =====================================================================

CREATE TABLE clientes (id INT PRIMARY KEY, nombre VARCHAR(30), saldo DECIMAL(8,2));
SELECT nombre FROM clientes WHERE saldo > 100 @ 2;            -- ESPERA LEXICO
SELECT id, nombre FROM clientes WHERE nombre = 'Ana' # comentario;  -- ESPERA LEXICO
INSERT INTO clientes VALUES (1, 'Luis', $500);                -- ESPERA LEXICO
SELECT ¿nombre? FROM clientes;                                -- ESPERA LEXICO x2
