-- =====================================================================
-- Funciones, recursión y alcance de variables
--   Una variable global y un parámetro/variable local pueden llamarse
--   igual: dentro de la función manda la local y la global no cambia.
-- =====================================================================

DECLARE n INT = 100;
DECLARE mensaje VARCHAR(30) = 'variable global';

CREATE FUNCTION fibonacci(n INT) INT BEGIN
    SELECT CASE WHEN n <= 1 THEN n ELSE fibonacci(n - 1) + fibonacci(n - 2) END;
END;

CREATE FUNCTION potencia(base INT, exponente INT) INT BEGIN
    SELECT CASE WHEN exponente = 0 THEN 1 ELSE base * potencia(base, exponente - 1) END;
END;

CREATE FUNCTION describir(valor INT) VARCHAR(40) BEGIN
    DECLARE mensaje VARCHAR(30) = 'local';
    SELECT CASE
               WHEN valor < 0 THEN 'negativo'
               WHEN valor = 0 THEN 'cero'
               ELSE CASE WHEN valor % 2 = 0 THEN 'par, ' || mensaje
                         ELSE 'impar, ' || mensaje
                    END
           END;
END;

CREATE FUNCTION promedio3(a DECIMAL(8,2), b DECIMAL(8,2), c DECIMAL(8,2)) DECIMAL(8,2) BEGIN
    SELECT ROUND((a + b + c) / 3, 2);
END;

SELECT fibonacci(10) AS fib_10, potencia(2, 10) AS dos_a_la_10, promedio3(7, 8.5, 10) AS promedio;
SELECT describir(7) AS siete, describir(8) AS ocho, describir(0) AS cero, describir(-3) AS menos_tres;

-- n y mensaje globales siguen intactos después de las llamadas
SELECT n AS n_global, mensaje AS mensaje_global, fibonacci(n - 90) AS fib_de_n_menos_90;

-- Funciones dentro de expresiones más grandes
SELECT potencia(3, 4) - fibonacci(7) * 2 AS calculo,
       CASE WHEN fibonacci(12) > potencia(2, 7) THEN 'fib(12) gana' ELSE 'potencia gana' END AS comparacion;
