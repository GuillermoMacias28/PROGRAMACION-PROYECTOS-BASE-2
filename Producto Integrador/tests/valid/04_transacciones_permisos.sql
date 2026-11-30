-- =====================================================================
-- Transacciones (TCL), permisos (DCL), triggers y vistas
-- =====================================================================

CREATE TABLE cuentas (
    id INT PRIMARY KEY,
    titular VARCHAR(30) NOT NULL,
    saldo DECIMAL(12,2) CHECK (saldo >= 0)
);

CREATE TABLE movimientos (
    n INT AUTO_INCREMENT PRIMARY KEY,
    descripcion VARCHAR(40)
);

-- El trigger registra cada cambio en la tabla cuentas
CREATE TRIGGER registrar ON cuentas BEGIN
    INSERT INTO movimientos (descripcion) VALUES ('cambio en cuentas');
END;

INSERT INTO cuentas VALUES (1, 'Ana', 1000), (2, 'Luis', 500), (3, 'Marta', 250);

CREATE VIEW saldos_altos AS SELECT titular, saldo FROM cuentas WHERE saldo >= 500;
SELECT * FROM saldos_altos;

-- Permisos
GRANT SELECT, UPDATE ON cuentas TO cajero;
GRANT ALL ON movimientos TO auditor, gerente;
REVOKE UPDATE ON cuentas FROM cajero;
DENY DELETE ON cuentas TO cajero;

-- Transferencia con punto de guardado
BEGIN TRANSACTION;
UPDATE cuentas SET saldo = saldo - 200 WHERE id = 1;
UPDATE cuentas SET saldo = saldo + 200 WHERE id = 2;
SAVEPOINT transferencia;
DELETE FROM cuentas WHERE id = 3;
SELECT id, titular, saldo FROM cuentas ORDER BY id;
ROLLBACK TO SAVEPOINT transferencia;
SELECT id, titular, saldo FROM cuentas ORDER BY id;
COMMIT;

-- ROLLBACK completo: deshace datos y también cambios de esquema
BEGIN TRANSACTION;
CREATE TABLE temporal (x INT);
UPDATE cuentas SET saldo = 0;
DROP TABLE movimientos;
ROLLBACK;

SELECT id, titular, saldo FROM cuentas ORDER BY id;
SELECT COUNT(*) AS movimientos_registrados FROM movimientos;
SELECT * FROM saldos_altos;
