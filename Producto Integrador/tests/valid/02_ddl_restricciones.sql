-- =====================================================================
-- DDL y DML: creación de objetos, restricciones y modificación de datos
--   CREATE DATABASE / SCHEMA / TABLE / INDEX, PRIMARY KEY, FOREIGN KEY,
--   UNIQUE, CHECK, DEFAULT, AUTO_INCREMENT, ALTER TABLE, INSERT, UPDATE,
--   DELETE, TRUNCATE, RENAME y DROP
-- =====================================================================

CREATE DATABASE escuela;
CREATE SCHEMA academico;

CREATE TABLE alumnos (
    matricula INT PRIMARY KEY,
    nombre VARCHAR(40) NOT NULL,
    carrera VARCHAR(10) DEFAULT 'ISC',
    promedio DECIMAL(4,2) CHECK (promedio >= 0 AND promedio <= 10)
);

CREATE TABLE materias (
    clave VARCHAR(8) PRIMARY KEY,
    nombre VARCHAR(40) NOT NULL UNIQUE,
    creditos INT DEFAULT 5
);

CREATE TABLE inscripciones (
    id INT AUTO_INCREMENT PRIMARY KEY,
    matricula INT NOT NULL,
    clave VARCHAR(8) NOT NULL,
    calificacion INT,
    CONSTRAINT fk_alumno FOREIGN KEY (matricula) REFERENCES alumnos (matricula),
    CONSTRAINT fk_materia FOREIGN KEY (clave) REFERENCES materias (clave),
    CHECK (calificacion BETWEEN 0 AND 100)
);

CREATE UNIQUE INDEX idx_inscripcion ON inscripciones (matricula, clave);

INSERT INTO alumnos (matricula, nombre, promedio) VALUES
    (1001, 'Andrea Salinas', 9.4), (1002, 'Bruno Castillo', 8.1), (1003, 'Carla Ibarra', 7.6);
INSERT INTO alumnos VALUES (1004, 'Diego Fuentes', 'IME', 8.8);

INSERT INTO materias (clave, nombre, creditos) VALUES
    ('PSB2', 'Programación de Sistemas de Base 2', 8), ('BD1', 'Bases de Datos', 6);
INSERT INTO materias (clave, nombre) VALUES ('RED', 'Redes de Computadoras');

INSERT INTO inscripciones (matricula, clave, calificacion) VALUES
    (1001, 'PSB2', 95), (1001, 'BD1', 88), (1002, 'PSB2', 65),
    (1003, 'RED', 72), (1004, 'PSB2', NULL);

SELECT * FROM alumnos;
SELECT * FROM inscripciones;

-- ALTER TABLE: agregar, renombrar y cambiar el tipo de columnas
ALTER TABLE alumnos ADD COLUMN correo VARCHAR(60);
ALTER TABLE alumnos RENAME COLUMN carrera TO programa;
ALTER TABLE materias ALTER COLUMN creditos BIGINT;

UPDATE alumnos SET correo = LOWER(SUBSTR(nombre, 1, 5)) || '@uat.edu.mx';
UPDATE inscripciones SET calificacion = calificacion + 5 WHERE calificacion < 70;
DELETE FROM inscripciones WHERE calificacion IS NULL;

SELECT a.nombre, a.programa, a.correo, m.nombre AS materia, i.calificacion
FROM inscripciones AS i
INNER JOIN alumnos AS a ON i.matricula = a.matricula
INNER JOIN materias AS m ON i.clave = m.clave
ORDER BY a.nombre, i.calificacion DESC;

TRUNCATE TABLE inscripciones;
SELECT COUNT(*) AS inscripciones_restantes FROM inscripciones;

ALTER TABLE alumnos DROP COLUMN correo;
RENAME TABLE materias TO asignaturas;
SELECT clave, nombre, creditos FROM asignaturas ORDER BY creditos DESC;

DROP INDEX idx_inscripcion;
DROP TABLE inscripciones;
DROP TABLE alumnos;
DROP SCHEMA academico;
