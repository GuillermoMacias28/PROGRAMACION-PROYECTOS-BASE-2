-- =====================================================================
-- Programa válido complejo: nómina de una empresa
--   * funciones con parámetros y valor de retorno (CREATE FUNCTION)
--   * variables globales (DECLARE) y locales (parámetros y DECLARE
--     dentro de una función)
--   * control de flujo anidado (CASE dentro de CASE) y recursión
--   * expresiones aritméticas y comparativas, JOIN, GROUP BY, HAVING
--     y subconsulta correlacionada
-- =====================================================================

-- Variables globales
DECLARE tasa_isr DECIMAL(5,2) = 0.10;
DECLARE bono_base INT = 500;

CREATE TABLE departamentos (
    id INT PRIMARY KEY,
    nombre VARCHAR(30) NOT NULL UNIQUE,
    presupuesto DECIMAL(12,2) DEFAULT 0
);

CREATE TABLE empleados (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(40) NOT NULL,
    salario DECIMAL(10,2) CHECK (salario > 0),
    antiguedad INT DEFAULT 0,
    dept_id INT REFERENCES departamentos(id),
    activo BOOLEAN DEFAULT TRUE
);

INSERT INTO departamentos (id, nombre, presupuesto) VALUES
    (1, 'Ventas', 300000), (2, 'Sistemas', 500000), (3, 'Compras', 150000);

INSERT INTO empleados (nombre, salario, antiguedad, dept_id) VALUES
    ('Ana', 45000, 2, 1), ('Luis', 120000, 8, 2), ('Marta', 98000, 5, 2),
    ('Pedro', 30000, 1, 1), ('Sofia', 150000, 12, 2), ('Jorge', 52000, 3, 3);

-- Función con parámetro, variable local (extra) y variable global (tasa_isr)
CREATE FUNCTION impuesto(monto DECIMAL(10,2)) DECIMAL(10,2) BEGIN
    DECLARE extra DECIMAL(5,2) = 0.05;
    SELECT CASE WHEN monto > 100000 THEN monto * (tasa_isr + extra)
                ELSE monto * tasa_isr
           END;
END;

-- Control de flujo anidado: un CASE dentro de otro CASE
CREATE FUNCTION bono(salario DECIMAL(10,2), anios INT) INT BEGIN
    SELECT CASE
               WHEN anios >= 10 THEN
                   CASE WHEN salario > 100000 THEN bono_base * 4 ELSE bono_base * 3 END
               WHEN anios >= 3 THEN bono_base * 2
               ELSE bono_base
           END;
END;

-- Función recursiva
CREATE FUNCTION factorial(n INT) INT BEGIN
    SELECT CASE WHEN n <= 1 THEN 1 ELSE n * factorial(n - 1) END;
END;

SELECT factorial(5) AS cinco_factorial, factorial(10) AS diez_factorial;

-- Las funciones se usan dentro de una consulta con JOIN y comparaciones
SELECT e.nombre, d.nombre AS departamento, e.salario,
       impuesto(e.salario) AS isr,
       bono(e.salario, e.antiguedad) AS bono,
       e.salario - impuesto(e.salario) + bono(e.salario, e.antiguedad) AS neto
FROM empleados AS e
INNER JOIN departamentos AS d ON e.dept_id = d.id
WHERE e.activo = TRUE AND e.salario BETWEEN 40000 AND 160000
ORDER BY neto DESC;

-- Agregados por departamento
SELECT d.nombre AS departamento, COUNT(e.id) AS empleados,
       SUM(e.salario) AS nomina, ROUND(AVG(e.salario), 2) AS promedio
FROM departamentos AS d
LEFT JOIN empleados AS e ON e.dept_id = d.id
GROUP BY d.nombre
HAVING COUNT(e.id) > 0
ORDER BY nomina DESC;

-- Subconsulta correlacionada: quién gana más que el promedio de su departamento
SELECT e.nombre, e.salario
FROM empleados AS e
WHERE e.salario > (SELECT AVG(x.salario) FROM empleados AS x WHERE x.dept_id = e.dept_id)
ORDER BY e.salario DESC;

UPDATE empleados SET salario = salario * 1.05 WHERE antiguedad >= 5 AND dept_id = 2;
DELETE FROM empleados WHERE salario < 35000;

SELECT nombre, salario, antiguedad FROM empleados ORDER BY salario DESC;

-- Las variables globales siguen intactas después de llamar a las funciones
SELECT tasa_isr AS tasa_global, bono_base AS bono_global, impuesto(200000) AS isr_200k;
