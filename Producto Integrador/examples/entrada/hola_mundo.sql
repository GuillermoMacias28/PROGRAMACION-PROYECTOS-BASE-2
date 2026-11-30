-- Primer programa: expresiones y funciones escalares sin tablas
SELECT 'Hola, mundo' AS saludo,
       2 + 3 * 4 AS aritmetica,
       (2 + 3) * 4 AS con_parentesis,
       UPPER('sqlexer') AS nombre,
       LENGTH('transpilador') AS letras,
       10 / 4 AS division_entera,
       10 / 4.0 AS division_decimal,
       CASE WHEN 7 % 2 = 0 THEN 'par' ELSE 'impar' END AS siete_es;
