-- =====================================================================
-- Identificadores NO DECLARADOS y reglas de ALCANCE
--   Los parámetros y los DECLARE de una función son locales: no existen
--   fuera de ella.
-- =====================================================================

CREATE TABLE alumnos (matricula INT PRIMARY KEY, nombre VARCHAR(30), promedio DECIMAL(4,2));
DECLARE minimo DECIMAL(4,2) = 7.0;

CREATE FUNCTION aprobado(calificacion DECIMAL(4,2)) BOOLEAN BEGIN
    DECLARE umbral DECIMAL(4,2) = 7.0;
    SELECT calificacion >= umbral;
END;

SELECT umbral AS u;                                           -- ESPERA SEMANTICO
SELECT calificacion FROM alumnos;                             -- ESPERA SEMANTICO
SELECT nombre FROM alumnos WHERE promedio >= maximo;          -- ESPERA SEMANTICO
SELECT a.correo FROM alumnos AS a;                            -- ESPERA SEMANTICO
SELECT x.nombre FROM alumnos AS a;                            -- ESPERA SEMANTICO
UPDATE alumnos SET promedio = 9 WHERE carrera = 'ISC';        -- ESPERA SEMANTICO
SELECT contador + 1 AS siguiente;                             -- ESPERA SEMANTICO
DECLARE contador INT = 0;
SELECT nombre FROM alumnos WHERE aprobado(promedio) = TRUE AND promedio >= minimo;

CREATE FUNCTION mal_alcance(x INT) INT BEGIN
    SELECT x + y;                                             -- ESPERA SEMANTICO
END;
