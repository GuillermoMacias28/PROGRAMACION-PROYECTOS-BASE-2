-- ============================================================
-- PRUEBA COMPLETA: ejercita DDL, DML, DCL y TCL en un solo flujo
-- ============================================================

-- DDL: crear tablas con restricciones
CREATE TABLE departamentos (
    id INT PRIMARY KEY,
    nombre VARCHAR(50) NOT NULL
);

CREATE TABLE empleados (
    id INT PRIMARY KEY,
    nombre VARCHAR(50) NOT NULL,
    salario DECIMAL(10, 2) DEFAULT 0,
    dept_id INT REFERENCES departamentos(id),
    activo BOOLEAN
);

CREATE INDEX idx_dept ON empleados (dept_id);

-- DCL
GRANT SELECT, UPDATE ON empleados TO analista;
REVOKE DELETE ON empleados FROM analista;

-- TCL
BEGIN TRANSACTION;

-- DML: variables e inserciones
DECLARE contador INT;

INSERT INTO departamentos (id, nombre) VALUES (1, 'Ventas');
INSERT INTO empleados (id, nombre, salario, dept_id, activo)
    VALUES (1, 'Ana', 45000, 1, TRUE);

UPDATE empleados SET salario = salario * 1.1 WHERE dept_id = 1;

-- SELECT con CTE, JOIN, CASE WHEN, window function y agregaciones
WITH EstadisticasDept AS (
    SELECT
        e.dept_id,
        COUNT(e.id) AS total_empleados,
        AVG(e.salario) OVER (PARTITION BY e.dept_id) AS salario_promedio,
        CASE
            WHEN e.salario > 100000 THEN 'Alto'
            ELSE 'Normal'
        END AS clasificacion
    FROM empleados AS e
    WHERE e.activo = TRUE
    GROUP BY e.dept_id, e.salario
)
SELECT ed.dept_id, ed.total_empleados, d.nombre
FROM EstadisticasDept AS ed
INNER JOIN departamentos AS d ON ed.dept_id = d.id
WHERE ed.total_empleados > 0
ORDER BY ed.dept_id DESC;

-- Subconsulta
SELECT nombre FROM empleados
WHERE dept_id IN (SELECT id FROM departamentos WHERE nombre = 'Ventas');

DELETE FROM empleados WHERE activo = FALSE;

-- DDL: modificar y limpiar
ALTER TABLE empleados ADD COLUMN correo VARCHAR(100);
TRUNCATE TABLE empleados;
DROP TABLE empleados;

COMMIT;
