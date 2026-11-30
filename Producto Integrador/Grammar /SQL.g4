grammar SQL;

programa
    : sentencia* EOF
    ;

sentencia
    : (selectStatement
      | insertStatement
      | updateStatement
      | deleteStatement
      | declareStatement
      | grantStatement
      | revokeStatement
      | denyStatement
      | createStatement
      | alterStatement
      | dropStatement
      | truncateStatement
      | renameStatement
      | beginStatement
      | commitStatement
      | rollbackStatement
      | savepointStatement
      ) PUNTO_COMA?
    ;

// ---------- SELECT ----------

selectStatement
    : withClause? querySpecification (setOperator querySpecification)*
      orderByClause?
      limitOffsetClause?
    ;

withClause
    : WITH cteDefinition (COMA cteDefinition)*
    ;

cteDefinition
    : nombre=IDENTIFICADOR (PAREN_IZQ columnaLista PAREN_DER)? AS PAREN_IZQ selectStatement PAREN_DER
    ;

querySpecification
    : SELECT (DISTINCT | ALL)? (TOP NUMERO_ENTERO)? selectList
      fromClause?
      whereClause?
      groupByClause?
      havingClause?
    ;

setOperator
    : UNION ALL?
    | INTERSECT
    | EXCEPT
    ;

selectList
    : selectItem (COMA selectItem)*
    ;

selectItem
    : MULT                              # itemTodasColumnas
    | expresion (AS? alias)?            # itemExpresion
    ;

alias
    : IDENTIFICADOR
    | IDENTIFICADOR_QUOTED
    ;

fromClause
    : FROM tableSource (COMA tableSource)*
    ;

tableSource
    : tablePrimary joinPart*
    ;

tablePrimary
    : tableName (AS? alias)?                                  # tablaSimple
    | PAREN_IZQ selectStatement PAREN_DER (AS? alias)?         # tablaSubconsulta
    ;

tableName
    : (IDENTIFICADOR PUNTO)? IDENTIFICADOR
    ;

joinPart
    : (INNER | (LEFT | RIGHT | FULL) OUTER? | CROSS)? JOIN tablePrimary (ON expresion)?
    ;

whereClause
    : WHERE expresion
    ;

groupByClause
    : GROUP BY expresion (COMA expresion)*
    ;

havingClause
    : HAVING expresion
    ;

orderByClause
    : ORDER BY orderItem (COMA orderItem)*
    ;

orderItem
    : expresion (ASC | DESC)? (NULLS (FIRST | LAST))?
    ;

limitOffsetClause
    : LIMIT NUMERO_ENTERO (OFFSET NUMERO_ENTERO)?
    | OFFSET NUMERO_ENTERO ROWS (FETCH NEXT NUMERO_ENTERO ROWS ONLY)?
    ;

columnaLista
    : IDENTIFICADOR (COMA IDENTIFICADOR)*
    ;

// ---------- INSERT / UPDATE / DELETE ----------

insertStatement
    : INSERT INTO tableName (PAREN_IZQ columnaLista PAREN_DER)?
      VALUES valueList (COMA valueList)*
    ;

valueList
    : PAREN_IZQ expresion (COMA expresion)* PAREN_DER
    ;

updateStatement
    : UPDATE tableName SET asignacion (COMA asignacion)* whereClause?
    ;

asignacion
    : IDENTIFICADOR IGUAL expresion
    ;

deleteStatement
    : DELETE FROM tableName whereClause?
    ;

// ---------- DECLARE ----------

declareStatement
    : DECLARE IDENTIFICADOR tipoDato (IGUAL expresion)?
    ;

tipoDato
    : T_INT | T_BIGINT | T_SMALLINT | T_FLOAT | T_DOUBLE
    | T_NUMERIC (PAREN_IZQ NUMERO_ENTERO (COMA NUMERO_ENTERO)? PAREN_DER)?
    | T_DECIMAL (PAREN_IZQ NUMERO_ENTERO (COMA NUMERO_ENTERO)? PAREN_DER)?
    | T_CHAR (PAREN_IZQ NUMERO_ENTERO PAREN_DER)?
    | T_VARCHAR (PAREN_IZQ NUMERO_ENTERO PAREN_DER)?
    | T_NVARCHAR (PAREN_IZQ NUMERO_ENTERO PAREN_DER)?
    | T_TEXT | T_BOOLEAN | T_DATE | T_TIME | T_DATETIME | T_TIMESTAMP
    | T_JSON | T_BLOB | T_XML | T_UUID | T_MONEY
    ;

// ---------- DCL: GRANT / REVOKE / DENY ----------

grantStatement
    : GRANT privilegio (COMA privilegio)* ON tableName TO IDENTIFICADOR (COMA IDENTIFICADOR)*
    ;

revokeStatement
    : REVOKE privilegio (COMA privilegio)* ON tableName FROM IDENTIFICADOR (COMA IDENTIFICADOR)*
    ;

denyStatement
    : DENY privilegio (COMA privilegio)* ON tableName TO IDENTIFICADOR (COMA IDENTIFICADOR)*
    ;

privilegio
    : SELECT | INSERT | UPDATE | DELETE | ALL
    ;

// ---------- DDL: CREATE ----------

createStatement
    : createTableStatement
    | createViewStatement
    | createIndexStatement
    | createDatabaseStatement
    | createSchemaStatement
    | createProcedureStatement
    | createFunctionStatement
    | createTriggerStatement
    | createSequenceStatement
    | createTypeStatement
    ;

createTableStatement
    : CREATE TABLE tableName PAREN_IZQ tableElement (COMA tableElement)* PAREN_DER
    ;

tableElement
    : columnDefinition
    | tableConstraint
    ;

columnDefinition
    : IDENTIFICADOR tipoDato columnConstraint*
    ;

columnConstraint
    : NOT NULL_KW
    | NULL_KW
    | DEFAULT expresion
    | PRIMARY KEY
    | UNIQUE
    | AUTO_INCREMENT
    | REFERENCES tableName (PAREN_IZQ IDENTIFICADOR PAREN_DER)?
    | CHECK PAREN_IZQ expresion PAREN_DER
    ;

tableConstraint
    : (CONSTRAINT IDENTIFICADOR)?
      ( PRIMARY KEY PAREN_IZQ columnaLista PAREN_DER
      | FOREIGN KEY PAREN_IZQ columnaLista PAREN_DER REFERENCES tableName PAREN_IZQ columnaLista PAREN_DER
      | UNIQUE PAREN_IZQ columnaLista PAREN_DER
      | CHECK PAREN_IZQ expresion PAREN_DER
      )
    ;

createViewStatement
    : CREATE VIEW tableName AS selectStatement
    ;

createIndexStatement
    : CREATE UNIQUE? INDEX IDENTIFICADOR ON tableName PAREN_IZQ columnaLista PAREN_DER
    ;

createDatabaseStatement
    : CREATE DATABASE IDENTIFICADOR
    ;

createSchemaStatement
    : CREATE SCHEMA IDENTIFICADOR
    ;

createProcedureStatement
    : CREATE PROCEDURE IDENTIFICADOR PAREN_IZQ (parametro (COMA parametro)*)? PAREN_DER AS? BEGIN sentencia* END_KW
    ;

createFunctionStatement
    : CREATE FUNCTION IDENTIFICADOR PAREN_IZQ (parametro (COMA parametro)*)? PAREN_DER tipoDato AS? BEGIN sentencia* END_KW
    ;

parametro
    : IDENTIFICADOR tipoDato
    ;

createTriggerStatement
    : CREATE TRIGGER IDENTIFICADOR ON tableName AS? BEGIN sentencia* END_KW
    ;

createSequenceStatement
    : CREATE SEQUENCE IDENTIFICADOR
    ;

createTypeStatement
    : CREATE TYPE IDENTIFICADOR
    ;

// ---------- DDL: ALTER / DROP / TRUNCATE / RENAME ----------

alterStatement
    : ALTER TABLE tableName alterAction (COMA alterAction)*
    ;

alterAction
    : ADD COLUMN? columnDefinition
    | ADD tableConstraint
    | DROP COLUMN? IDENTIFICADOR
    | DROP CONSTRAINT IDENTIFICADOR
    | ALTER COLUMN IDENTIFICADOR tipoDato
    | RENAME COLUMN? IDENTIFICADOR TO IDENTIFICADOR
    ;

dropStatement
    : DROP (TABLE | VIEW | INDEX | DATABASE | SCHEMA | PROCEDURE | FUNCTION | TRIGGER | SEQUENCE | TYPE)
      IDENTIFICADOR (CASCADE | RESTRICT)?
    ;

truncateStatement
    : TRUNCATE TABLE tableName
    ;

renameStatement
    : RENAME TABLE tableName TO tableName
    ;

// ---------- TCL: BEGIN / COMMIT / ROLLBACK / SAVEPOINT ----------

beginStatement
    : BEGIN TRANSACTION? IDENTIFICADOR?
    ;

commitStatement
    : COMMIT TRANSACTION?
    ;

rollbackStatement
    : ROLLBACK (TRANSACTION | TO SAVEPOINT? IDENTIFICADOR)?
    ;

savepointStatement
    : SAVEPOINT IDENTIFICADOR
    ;

// ---------- EXPRESIONES ----------
// Ordenadas de mayor a menor precedencia (ANTLR4 resuelve
// la recursión izquierda usando el orden de las alternativas).

expresion
    : PAREN_IZQ expresion PAREN_DER                                              # exprParen
    | PAREN_IZQ selectStatement PAREN_DER                                        # exprSubquery
    | EXISTS PAREN_IZQ selectStatement PAREN_DER                                 # exprExists
    | caseExpression                                                             # exprCase
    | functionCall                                                               # exprFuncion
    | columnaReferencia                                                          # exprColumna
    | literal                                                                    # exprLiteral
    | (RESTA | SUMA) expresion                                                   # exprUnario
    | expresion (MULT | DIV | MODULO) expresion                                  # exprMulDiv
    | expresion (SUMA | RESTA) expresion                                         # exprAddSub
    | expresion CONCAT_OP expresion                                              # exprConcat
    | expresion (MAYOR | MENOR | MAYOR_IGUAL | MENOR_IGUAL | IGUAL | DIFERENTE) expresion  # exprComparacion
    | expresion NOT? BETWEEN expresion AND_KW expresion                          # exprBetween
    | expresion NOT? IN_KW PAREN_IZQ (expresion (COMA expresion)* | selectStatement) PAREN_DER  # exprIn
    | expresion NOT? LIKE expresion                                              # exprLike
    | expresion NOT? ILIKE expresion                                             # exprILike
    | expresion IS NOT? NULL_KW                                                  # exprIsNull
    | NOT expresion                                                              # exprNot
    | expresion AND_KW expresion                                                 # exprAnd
    | expresion OR_KW expresion                                                  # exprOr
    ;

caseExpression
    : CASE expresion? (WHEN expresion THEN expresion)+ (ELSE expresion)? END_KW
    ;

functionCall
    : nombreFuncion PAREN_IZQ (DISTINCT? argumentos)? PAREN_DER overClause?
    ;

nombreFuncion
    : F_COUNT | F_SUM | F_AVG | F_MAX | F_MIN | F_COALESCE | F_NULLIF | F_CAST
    | F_UPPER | F_LOWER | F_LENGTH | F_TRIM | F_CONCAT | F_SUBSTR | F_NOW
    | F_ROUND | F_ABS | F_FLOOR | F_CEIL | IDENTIFICADOR
    ;

argumentos
    : MULT
    | expresion (COMA expresion)*
    ;

overClause
    : OVER PAREN_IZQ
        (PARTITION BY expresion (COMA expresion)*)?
        (ORDER BY orderItem (COMA orderItem)*)?
      PAREN_DER
    ;

columnaReferencia
    : (IDENTIFICADOR PUNTO)? IDENTIFICADOR
    | (IDENTIFICADOR PUNTO)? IDENTIFICADOR_QUOTED
    ;

literal
    : NUMERO_ENTERO
    | NUMERO_DECIMAL
    | CADENA_TEXTO
    | NULL_KW
    ;

// ============================================================
//  REGLAS DE LEXER (análisis léxico) — sin cambios
// ============================================================

//  1. PALABRAS RESERVADAS — DML
SELECT      : [Ss][Ee][Ll][Ee][Cc][Tt] ;
FROM        : [Ff][Rr][Oo][Mm] ;
WHERE       : [Ww][Hh][Ee][Rr][Ee] ;
INSERT      : [Ii][Nn][Ss][Ee][Rr][Tt] ;
INTO        : [Ii][Nn][Tt][Oo] ;
VALUES      : [Vv][Aa][Ll][Uu][Ee][Ss] ;
UPDATE      : [Uu][Pp][Dd][Aa][Tt][Ee] ;
SET         : [Ss][Ee][Tt] ;
DELETE      : [Dd][Ee][Ll][Ee][Tt][Ee] ;
MERGE       : [Mm][Ee][Rr][Gg][Ee] ;


//  2. PALABRAS RESERVADAS — Cláusulas de consulta
JOIN        : [Jj][Oo][Ii][Nn] ;
INNER       : [Ii][Nn][Nn][Ee][Rr] ;
LEFT        : [Ll][Ee][Ff][Tt] ;
RIGHT       : [Rr][Ii][Gg][Hh][Tt] ;
FULL        : [Ff][Uu][Ll][Ll] ;
OUTER       : [Oo][Uu][Tt][Ee][Rr] ;
CROSS       : [Cc][Rr][Oo][Ss][Ss] ;
ON          : [Oo][Nn] ;
GROUP       : [Gg][Rr][Oo][Uu][Pp] ;
BY          : [Bb][Yy] ;
ORDER       : [Oo][Rr][Dd][Ee][Rr] ;
HAVING      : [Hh][Aa][Vv][Ii][Nn][Gg] ;
LIMIT       : [Ll][Ii][Mm][Ii][Tt] ;
OFFSET      : [Oo][Ff][Ff][Ss][Ee][Tt] ;
DISTINCT    : [Dd][Ii][Ss][Tt][Ii][Nn][Cc][Tt] ;
ALL         : [Aa][Ll][Ll] ;
AS          : [Aa][Ss] ;
UNION       : [Uu][Nn][Ii][Oo][Nn] ;
INTERSECT   : [Ii][Nn][Tt][Ee][Rr][Ss][Ee][Cc][Tt] ;
EXCEPT      : [Ee][Xx][Cc][Ee][Pp][Tt] ;
SUBQUERY    : [Ss][Uu][Bb][Qq][Uu][Ee][Rr][Yy] ;


//  3. PALABRAS RESERVADAS — DDL 
CREATE      : [Cc][Rr][Ee][Aa][Tt][Ee] ;
TABLE       : [Tt][Aa][Bb][Ll][Ee] ;
VIEW        : [Vv][Ii][Ee][Ww] ;
INDEX       : [Ii][Nn][Dd][Ee][Xx] ;
DATABASE    : [Dd][Aa][Tt][Aa][Bb][Aa][Ss][Ee] ;
SCHEMA      : [Ss][Cc][Hh][Ee][Mm][Aa] ;
ALTER       : [Aa][Ll][Tt][Ee][Rr] ;
DROP        : [Dd][Rr][Oo][Pp] ;
TRUNCATE    : [Tt][Rr][Uu][Nn][Cc][Aa][Tt][Ee] ;
RENAME      : [Rr][Ee][Nn][Aa][Mm][Ee] ;
ADD         : [Aa][Dd][Dd] ;
COLUMN      : [Cc][Oo][Ll][Uu][Mm][Nn] ;
CONSTRAINT  : [Cc][Oo][Nn][Ss][Tt][Rr][Aa][Ii][Nn][Tt] ;
PRIMARY     : [Pp][Rr][Ii][Mm][Aa][Rr][Yy] ;
FOREIGN     : [Ff][Oo][Rr][Ee][Ii][Gg][Nn] ;
KEY         : [Kk][Ee][Yy] ;
REFERENCES  : [Rr][Ee][Ff][Ee][Rr][Ee][Nn][Cc][Ee][Ss] ;
UNIQUE      : [Uu][Nn][Ii][Qq][Uu][Ee] ;
CHECK       : [Cc][Hh][Ee][Cc][Kk] ;
DEFAULT     : [Dd][Ee][Ff][Aa][Uu][Ll][Tt] ;
NOT         : [Nn][Oo][Tt] ;
NULL_KW     : [Nn][Uu][Ll][Ll] ;
AUTO_INCREMENT : [Aa][Uu][Tt][Oo]'_'[Ii][Nn][Cc][Rr][Ee][Mm][Ee][Nn][Tt] | [Ss][Ee][Rr][Ii][Aa][Ll] ;



//  4. PALABRAS RESERVADAS — TCL

BEGIN       : [Bb][Ee][Gg][Ii][Nn] ;
COMMIT      : [Cc][Oo][Mm][Mm][Ii][Tt] ;
ROLLBACK    : [Rr][Oo][Ll][Ll][Bb][Aa][Cc][Kk] ;
SAVEPOINT   : [Ss][Aa][Vv][Ee][Pp][Oo][Ii][Nn][Tt] ;
TRANSACTION : [Tt][Rr][Aa][Nn][Ss][Aa][Cc][Tt][Ii][Oo][Nn] ;


//  5. PALABRAS RESERVADAS — Lógica condicional 
CASE        : [Cc][Aa][Ss][Ee] ;
WHEN        : [Ww][Hh][Ee][Nn] ;
THEN        : [Tt][Hh][Ee][Nn] ;
ELSE        : [Ee][Ll][Ss][Ee] ;
END_KW      : [Ee][Nn][Dd] ;
IF_KW       : [Ii][Ff] ;
EXISTS      : [Ee][Xx][Ii][Ss][Tt][Ss] ;
IN_KW       : [Ii][Nn] ;
BETWEEN     : [Bb][Ee][Tt][Ww][Ee][Ee][Nn] ;
LIKE        : [Ll][Ii][Kk][Ee] ;
ILIKE       : [Ii][Ll][Ii][Kk][Ee] ;
REGEXP      : [Rr][Ee][Gg][Ee][Xx][Pp] ;
IS          : [Ii][Ss] ;
AND_KW      : [Aa][Nn][Dd] ;
OR_KW       : [Oo][Rr] ;


//  6. TIPOS DE DATO

T_INT       : [Ii][Nn][Tt] | [Ii][Nn][Tt][Ee][Gg][Ee][Rr] ;
T_BIGINT    : [Bb][Ii][Gg][Ii][Nn][Tt] ;
T_SMALLINT  : [Ss][Mm][Aa][Ll][Ll][Ii][Nn][Tt] ;
T_FLOAT     : [Ff][Ll][Oo][Aa][Tt] ;
T_DOUBLE    : [Dd][Oo][Uu][Bb][Ll][Ee] ;
T_NUMERIC   : [Nn][Uu][Mm][Ee][Rr][Ii][Cc] | [Dd][Ee][Cc][Ii][Mm][Aa][Ll] ;
T_CHAR      : [Cc][Hh][Aa][Rr] ;
T_VARCHAR   : [Vv][Aa][Rr][Cc][Hh][Aa][Rr] ;
T_TEXT      : [Tt][Ee][Xx][Tt] ;
T_BOOLEAN   : [Bb][Oo][Oo][Ll][Ee][Aa][Nn] | [Bb][Oo][Oo][Ll] ;
T_DATE      : [Dd][Aa][Tt][Ee] ;
T_TIME      : [Tt][Ii][Mm][Ee] ;
T_DATETIME  : [Dd][Aa][Tt][Ee][Tt][Ii][Mm][Ee] ;
T_TIMESTAMP : [Tt][Ii][Mm][Ee][Ss][Tt][Aa][Mm][Pp] ;
T_JSON      : [Jj][Ss][Oo][Nn] ;
T_BLOB      : [Bb][Ll][Oo][Bb] ;


//  7. FUNCIONES AGREGADAS
F_COUNT     : [Cc][Oo][Uu][Nn][Tt] ;
F_SUM       : [Ss][Uu][Mm] ;
F_AVG       : [Aa][Vv][Gg] ;
F_MAX       : [Mm][Aa][Xx] ;
F_MIN       : [Mm][Ii][Nn] ;
F_COALESCE  : [Cc][Oo][Aa][Ll][Ee][Ss][Cc][Ee] ;
F_NULLIF    : [Nn][Uu][Ll][Ll][Ii][Ff] ;
F_CAST      : [Cc][Aa][Ss][Tt] ;
F_UPPER     : [Uu][Pp][Pp][Ee][Rr] ;
F_LOWER     : [Ll][Oo][Ww][Ee][Rr] ;
F_LENGTH    : [Ll][Ee][Nn][Gg][Tt][Hh] ;
F_TRIM      : [Tt][Rr][Ii][Mm] ;
F_CONCAT    : [Cc][Oo][Nn][Cc][Aa][Tt] ;
F_SUBSTR    : [Ss][Uu][Bb][Ss][Tt][Rr] | [Ss][Uu][Bb][Ss][Tt][Rr][Ii][Nn][Gg] ;
F_NOW       : [Nn][Oo][Ww] ;
F_ROUND     : [Rr][Oo][Uu][Nn][Dd] ;
F_ABS       : [Aa][Bb][Ss] ;
F_FLOOR     : [Ff][Ll][Oo][Oo][Rr] ;
F_CEIL      : [Cc][Ee][Ii][Ll] | [Cc][Ee][Ii][Ll][Ii][Nn][Gg] ;


//  8. OPERADORES ARITMÉTICOS
SUMA        : '+' ;
RESTA       : '-' ;
MULT        : '*' ;
DIV         : '/' ;
MODULO      : '%' ;
CONCAT_OP   : '||' ;   


// Consultas avanzadas
WITH        : [Ww][Ii][Tt][Hh] ;
FETCH       : [Ff][Ee][Tt][Cc][Hh] ;
NEXT        : [Nn][Ee][Xx][Tt] ;
ROWS        : [Rr][Oo][Ww][Ss] ;
ONLY        : [Oo][Nn][Ll][Yy] ;
TOP         : [Tt][Oo][Pp] ;

// Funciones de Ventana 
OVER        : [Oo][Vv][Ee][Rr] ;
PARTITION   : [Pp][Aa][Rr][Tt][Ii][Tt][Ii][Oo][Nn] ;

// Ordenamiento
ASC         : [Aa][Ss][Cc] ;
DESC        : [Dd][Ee][Ss][Cc] ;

// DDL Extendido
PROCEDURE   : [Pp][Rr][Oo][Cc][Ee][Dd][Uu][Rr][Ee] ;
FUNCTION    : [Ff][Uu][Nn][Cc][Tt][Ii][Oo][Nn] ;
TRIGGER     : [Tt][Rr][Ii][Gg][Gg][Ee][Rr] ;
SEQUENCE    : [Ss][Ee][Qq][Uu][Ee][Nn][Cc][Ee] ;
TYPE        : [Tt][Yy][Pp][Ee] ;
CASCADE     : [Cc][Aa][Ss][Cc][Aa][Dd][Ee] ;
RESTRICT    : [Rr][Ee][Ss][Tt][Rr][Ii][Cc][Tt] ;

// DCL 
TO          : [Tt][Oo];
GRANT       : [Gg][Rr][Aa][Nn][Tt] ;
REVOKE      : [Rr][Ee][Vv][Oo][Kk][Ee] ;
DENY        : [Dd][Ee][Nn][Yy] ;

// Operadores de conjuntos y lógica condicional
ANY         : [Aa][Nn][Yy] ;
SOME        : [Ss][Oo][Mm][Ee] ;
NULLS       : [Nn][Uu][Ll][Ll][Ss] ;
FIRST       : [Ff][Ii][Rr][Ss][Tt] ;
LAST        : [Ll][Aa][Ss][Tt] ;

//variables y ejecución
DECLARE     : [Dd][Ee][Cc][Ll][Aa][Rr][Ee] ;
EXEC        : [Ee][Xx][Ee][Cc] ([Uu][Tt][Ee])? ;

T_NVARCHAR  : [Nn][Vv][Aa][Rr][Cc][Hh][Aa][Rr] ;
T_XML       : [Xx][Mm][Ll] ;
T_UUID      : [Uu][Uu][Ii][Dd] ;
T_MONEY     : [Mm][Oo][Nn][Ee][Yy] ;
T_DECIMAL   : [Dd][Ee][Cc][Ii][Mm][Aa][Ll] ;


//OPERADORES RELACIONALES
IGUAL       : '=' ;
DIFERENTE   : '<>' | '!=' ;
MAYOR       : '>' ;
MENOR       : '<' ;
MAYOR_IGUAL : '>=' ;
MENOR_IGUAL : '<=' ;


//DELIMITADORES
PUNTO_COMA  : ';' ;
COMA        : ',' ;
PUNTO       : '.' ;
PAREN_IZQ   : '(' ;
PAREN_DER   : ')' ;


//LITERALES NUMÉRICAS
NUMERO_ENTERO
    : [0-9]+
    ;

NUMERO_DECIMAL
    : [0-9]+ '.' [0-9]+
    ;

//Cadena entre comillas simples
CADENA_TEXTO
    : '\'' ( '\'\'' | ~['\\] )* '\''
    ;

//  Identificador entre comillas dobles
IDENTIFICADOR_QUOTED
    : '`' ~[`]* '`'
    | '"' ~["]* '"'
    ;


//IDENTIFICADORES

IDENTIFICADOR
    : [a-zA-Z_] [a-zA-Z0-9_]*
    ;


//COMENTARIOS

COMENTARIO_LINEA
    : '--' ~[\r\n]* -> skip
    ;

COMENTARIO_BLOQUE
    : '/*' .*? '*/' -> skip
    ;


//ESPACIOS EN BLANCO Y SALTOS DE LÍNEA

ESPACIO
    : [ \t\r]+ -> skip
    ;

NUEVA_LINEA
    : '\n' -> skip
    ;


//CARÁCTER NO RECONOCIDO  

ERROR_LEXICO
    : .
    ;
