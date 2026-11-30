-- =====================================================================
-- Errores en TIEMPO DE EJECUCIÓN: el programa es válido (pasa léxico,
-- sintáctico y semántico) pero falla al ejecutarse. Cada sentencia con
-- error se reporta y las demás siguen ejecutándose.
-- =====================================================================

CREATE TABLE cuentas (id INT PRIMARY KEY, titular VARCHAR(20) NOT NULL, saldo DECIMAL(10,2) CHECK (saldo >= 0));
CREATE TABLE pagos (folio INT PRIMARY KEY, cuenta INT REFERENCES cuentas(id), monto DECIMAL(10,2));
DECLARE divisor INT = 0;

INSERT INTO cuentas VALUES (1, 'Ana', 500), (2, 'Luis', 0);
SELECT saldo / divisor AS division FROM cuentas;              -- ESPERA EJECUCION
INSERT INTO cuentas VALUES (1, 'Repetido', 10);               -- ESPERA EJECUCION
INSERT INTO pagos VALUES (100, 99, 50);                       -- ESPERA EJECUCION
UPDATE cuentas SET saldo = saldo - 600 WHERE id = 1;          -- ESPERA EJECUCION
SELECT (SELECT titular FROM cuentas) AS unico;                -- ESPERA EJECUCION
SELECT id, titular, saldo FROM cuentas ORDER BY id;
