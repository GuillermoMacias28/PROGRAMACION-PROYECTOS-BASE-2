-- =====================================================================
-- Errores SEMÁNTICOS: declaraciones, funciones y reglas de SQL
-- =====================================================================

CREATE TABLE empleados (id INT PRIMARY KEY, nombre VARCHAR(30) NOT NULL, salario DECIMAL(10,2), dept INT);
CREATE TABLE departamentos (id INT PRIMARY KEY, nombre VARCHAR(30));
DECLARE limite INT = 1000;

CREATE FUNCTION multiplicar(a INT, b INT) INT BEGIN
    SELECT a * b;
END;

SELECT multiplicar(10) AS resultado;                          -- ESPERA SEMANTICO
SELECT multiplicar(1, 2, 3) AS resultado;                     -- ESPERA SEMANTICO
UPDATE empleados SET multiplicar = 5 WHERE id = 1;            -- ESPERA SEMANTICO
INSERT INTO multiplicar VALUES (1, 2);                        -- ESPERA SEMANTICO
SELECT nombre FROM clientes;                                  -- ESPERA SEMANTICO
SELECT dividir(10, 2) AS resultado;                           -- ESPERA SEMANTICO
DECLARE limite INT = 5;                                       -- ESPERA SEMANTICO
CREATE TABLE empleados (id INT);                              -- ESPERA SEMANTICO
SELECT id FROM empleados, departamentos;                      -- ESPERA SEMANTICO
SELECT dept, COUNT(*) AS total FROM empleados;                -- ESPERA SEMANTICO
SELECT nombre FROM empleados WHERE SUM(salario) > 10;         -- ESPERA SEMANTICO
INSERT INTO empleados (id, salario) VALUES (1, 500);          -- ESPERA SEMANTICO
INSERT INTO empleados VALUES (1, 'Ana');                      -- ESPERA SEMANTICO
SELECT id FROM empleados UNION SELECT id, nombre FROM departamentos;  -- ESPERA SEMANTICO
DROP TABLE proveedores;                                       -- ESPERA SEMANTICO
ROLLBACK TO SAVEPOINT inexistente;                            -- ESPERA SEMANTICO
