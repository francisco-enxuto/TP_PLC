from ply import yacc
from lexer import lexer, tokens

# Regras gramaticais agrupadas




precedence = (
    ('left', 'OR'),
    ('left', 'AND'),
    ('right', 'NOT'),
    ('nonassoc', 'EQ', 'NE', 'LT', 'LE', 'GT', 'GE'),  # A .LT. B .LT. C é erro
    ('left', '+', '-'),
    ('left', '*', '/'),
    ('right', 'UMINUS'),                                # token "fictício"
)

# ===============================================================
# 1. Estrutura do programa OwO
# ===============================================================

def p_ficheiro(p):  # Assim o programa aceita funçoes , antes ao criar uma funçao dava erro no end da funçao
    "Ficheiro : UnidadesPrograma"
    p[0] = p[1]
    
def p_unidades_programa(p):
    """UnidadesPrograma : UnidadesPrograma UnidadePrograma
                        | UnidadePrograma"""
    p[0] = p[1] + [p[2]] if len(p) == 3 else [p[1]]

def p_unidade_programa(p):
    """UnidadePrograma  : Programa
                        | Funcao
                        | Subrotina"""
    p[0] = p[1]

def p_funcao(p):
    """Funcao   : FUNCTION VAR '(' ListaParams ')' Corpo END
                | Tipo FUNCTION VAR '(' ListaParams ')' Corpo END"""
    if len(p) == 8:
        p[0] = ('funcao', None, p[2], p[4], p[6])
    else:
        p[0] = ('funcao', p[1], p[3], p[5], p[7])

def p_programa(p):
    "Programa : PROGRAM VAR Corpo END"
    p[0] = ('programa', p[2], p[3])

# Corpo = declarações primeiro, depois instruções (como manda o Fortran 77)
def p_corpo(p):
    "Corpo : Declaracoes Instrucoes"
    p[0] = (p[1], p[2])
    
def p_subrotina(p):
    """Subrotina : SUBROUTINE VAR '(' ListaParams ')' Corpo END
                 | SUBROUTINE VAR Corpo END"""
    if len(p) == 8:
        p[0] = ('subrotina', p[2], p[4], p[6])
    else:
        p[0] = ('subrotina', p[2], [], p[3])

# ###############################################################
# 2. TwT Declarações ;3
# ###############################################################

def p_declaracoes(p):
    """Declaracoes : Declaracoes Declaracao
                   | """
    p[0] = p[1] +[p[2]] if len(p) == 3 else []

def p_declaracao(p):
    "Declaracao : Tipo ListaDecl"
    p[0] = ('decl', p[1], p[2])


def p_tipo(p):
    """Tipo : INTEGER
            | REAL
            | LOGICAL
            | CHARACTER
            | CHARACTER '*' INT"""
    p[0] = p[1] if len(p)==2 else ('CHARACTER', p[3])


def p_lista_decl(p):
    """ListaDecl : ListaDecl ',' ItemDecl
                 | ItemDecl"""
    p[0] = p[1] + [p[3]] if len(p) == 4 else [p[1]]


def p_item_decl(p):
    """ItemDecl : VAR
                | VAR '(' ListaInts ')'"""
    p[0] = (p[1], None) if len(p) == 2 else (p[1], p[3])


def p_lista_ints(p):
    """ListaInts : ListaInts ',' INT
                 | INT"""
    p[0] = p[1] + [p[3]] if len(p) == 4 else [p[1]]
    

def p_lista_params(p):
    """ListaParams  : ListaParams ',' VAR
                    | VAR"""
    p[0] = p[1] + [p[3]] if len(p) == 4 else [p[1]]




# /\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\
# 3.Instruções (cada uma pode ter um rótulo/label à frente) UwU
# /\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\/\

def p_instrucoes(p):
    """Instrucoes   : Instrucoes Linha
                    | """
    p[0] = p[1] +[p[2]] if len(p)==3 else []

def p_linha(p):
    """Linha    : INT Instrucao
                | Instrucao"""
    p[0] = ('label', p[1], p[2]) if len(p)==3 else p[1]

def p_instr_atrib(p):
    "Instrucao : Alvo '=' expr"
    p[0] = ('assign', p[1], p[3])

def p_instr_print(p):
    "Instrucao : PRINT '*' ',' ListaExpr"
    p[0] = ('print', p[4])

def p_instr_read(p):
    "Instrucao : READ '*' ',' ListaAlvos"
    p[0] = ('read', p[4])

def p_instr_do(p):
    """Instrucao    : DO INT VAR '=' expr ',' expr
                    | DO INT VAR '=' expr ',' expr ',' expr"""
    pos = p[9] if len(p)==10 else ('lit', 1)
    p[0] = ('do', p[2], p[3], p[5], p[7], pos)

def p_instr_continue(p):
    "Instrucao : CONTINUE"
    p[0] = ('continue',)

def p_instr_goto(p):
    "Instrucao : GOTO INT"
    p[0] = ('goto', p[2])


def p_instr_if_logico(p):
    "Instrucao : IF '(' expr ')' Instrucao"
    p[0] = ('if', p[3], [p[5]], [])
    
def p_instr_if_bloco(p):
    "Instrucao : IF '(' expr ')' THEN Instrucoes ParteElse FimIf"
    p[0] = ('if', p[3], p[6], p[7] )

def p_instr_return(p):
    "Instrucao : RETURN"
    p[0] = ('return',)
    
def p_instr_call(p):
    """Instrucao    : CALL VAR '(' ListaExpr ')'
                    | CALL VAR"""
    p[0] = ('call', p[2], p[4] if len(p) == 6 else [])

def p_parte_else(p):
    """ParteElse    : ELSE Instrucoes
                    | """
    p[0] = p[2] if len(p)==3 else []

def p_fim_if(p):
    """FimIf    : ENDIF
                | END IF"""
    pass


def p_alvo(p):
    """Alvo : VAR
            | VAR '(' ListaExpr ')'"""
    p[0] = ('var', p[1]) if len(p)==2 else ('index', p[1], p[3])


def p_lista_alvos(p):
    """ListaAlvos   : ListaAlvos ',' Alvo
                    | Alvo"""
    p[0] = p[1] + [p[3]] if len(p)==4 else [p[1]]


# ===============================================================
# 4. Expressões (a ambiguidade é resolvida pela tabela precedence)
# ???????????????  what the fuck area  ?????????????????????????
# ===============================================================
def p_expr_binaria(p):
    """expr : expr '+' expr
            | expr '-' expr
            | expr '*' expr
            | expr '/' expr
            | expr EQ expr
            | expr NE expr
            | expr LT expr
            | expr LE expr
            | expr GT expr
            | expr GE expr
            | expr AND expr
            | expr OR expr"""
    p[0] = ('binop', p[2], p[1], p[3])

def p_expr_unaria(p):
    """expr : '-' expr %prec UMINUS
            | '+' expr %prec UMINUS
            | NOT expr"""
    p[0] = ('unop', p[1], p[2])

def p_expr_parenteses(p):
    "expr : '(' expr ')'"
    p[0] = p[2]

def p_expr_literal(p):
    """expr : INT
            | FLOAT
            | STRING
            | TRUE
            | FALSE"""
    p[0] = ('lit', p[1])

# A(I) tanto pode ser elemento de array como chamada de função (MOD(N, I)).
# A sintaxe é igual: só a análise semântica (tabela de símbolos) distingue.
def p_expr_alvo(p):
    "expr : Alvo"
    p[0] = p[1]

def p_lista_expr(p):
    """ListaExpr    : ListaExpr ',' expr
                    | expr"""
    p[0] = p[1] + [p[3]] if len(p) == 4 else [p[1]]

# ===============================================================




# Mudar nomes das gramáticas
# def p_gramatica(p):
#    """
#    Programa : PROGRAM VAR Linhas END
#
#    Linhas  : Linhas Conteudo
#            | Linhas INT Conteudo
#            | Conteudo
#
#    Conteudo : PRINT '*' ',' Valores
#    Conteudo : Declaracao Variaveis
#    Conteudo : CONTINUE
#    Conteudo : DO INT VAR '=' VarInt ',' VarInt 
#    Conteudo : READ '*' ',' VAR
#    Conteudo : VAR '=' expression
#
#    Valores : Valores ',' Valor
#            | Valor
#    
#    Valor : VAR
#          | STRING
#          | TRUE
#          | FALSE
#          | INT
#
#    Declaracao : INTEGER
#               | REAL
#               | LOGICAL
#               | CHARACTER '*' INT
#
#    Variaveis : Variaveis ',' VAR
#              | VAR
#
#    VarInt : INT
#           | VAR
#           
#    expression : expression '+' term
#               | expression '-' term
#               | term   
#    term : term '*' factor
#         | term '/' factor
#         | factor
#    factor : Valor
#           | '(' expression ')'
#    """
#    pass

def p_error(p):
    if p:
        print(f"Erro sintático no token '{p.value}' (tipo {p.type}) na linha {p.lineno}")
    else:
        print("Erro sintático: fim inesperado do ficheiro (EOF)")
    parser.success = False

# Construção do parser (gera o autómato LALR(1))
parser = yacc.yacc(debug=False, write_tables=False)

exemplo1 = """
      PROGRAM FATORIAL
      INTEGER N, I, FAT
      PRINT *, 'Introduza um numero inteiro positivo:'
      READ *, N
      FAT = 1
      DO 10 I = 1, N
         FAT = FAT * I
   10 CONTINUE
      PRINT *, 'Fatorial de ', N, ': ', FAT
      END
"""
# for frase in exemplos:
parser.success = True  # Reinicialização essencial!
parser.parse(exemplo1, lexer=lexer)
if parser.success:
    print(f"✓ exemplo1 VÁLIDA:   {exemplo1}")
else:
    print(f"✗ exemplo1 INVÁLIDA: {exemplo1}")
    

exemplo2 = {
"primo": """\
      PROGRAM PRIMO
      INTEGER NUM, I
      LOGICAL ISPRIM
      PRINT *, 'Introduza um numero inteiro positivo:'
      READ *, NUM
      ISPRIM = .TRUE.
      I = 2
20    IF (I .LE. (NUM/2) .AND. ISPRIM) THEN
          IF (MOD(NUM, I) .EQ. 0) THEN
             ISPRIM = .FALSE.
          ENDIF
          I = I + 1
          GOTO 20
      ENDIF
      IF (ISPRIM) THEN
          PRINT *, NUM, ' e um numero primo'
      ELSE
          PRINT *, NUM, ' nao e um numero primo'
      ENDIF
      END
""",
"soma": """\
      PROGRAM SOMAARR
      INTEGER NUMS(5)
      INTEGER I, SOMA
      SOMA = 0
      PRINT *, 'Introduza 5 numeros inteiros:'
      DO 30 I = 1, 5
         READ *, NUMS(I)
         SOMA = SOMA + NUMS(I)
30    CONTINUE
      PRINT *, 'A soma dos numeros e: ', SOMA
      END
""",
"conversao": """\
      PROGRAM CONVERSAO
      INTEGER NUM, BASE, RESULT, CONVRT
      PRINT *, 'INTRODUZA UM NUMERO DECIMAL INTEIRO:'
      READ *, NUM
      DO 10 BASE = 2, 9
         RESULT = CONVRT(NUM, BASE)
         PRINT *, 'BASE ', BASE, ': ', RESULT
10    CONTINUE
      END

      INTEGER FUNCTION CONVRT(N, B)
      INTEGER N, B, QUOT, REM, POT, VAL
      VAL = 0
      POT = 1
      QUOT = N
20    IF (QUOT .GT. 0) THEN
         REM = MOD(QUOT, B)
         VAL = VAL + (REM * POT)
         QUOT = QUOT / B
         POT = POT * 10
         GOTO 20
      ENDIF
      CONVRT = VAL
      RETURN
      END
""",
}



# for frase in exemplos:
for nome, codigo in exemplo2.items():
    parser.success = True      # reinicializar antes de cada parse
    lexer.lineno = 1           # para os números de linha dos erros baterem certo
    ast = parser.parse(codigo, lexer=lexer)
    if parser.success:
        print(f"✓ VÁLIDA:   {nome}")
    else:
        print(f"✗ INVÁLIDA: {nome}\n{codigo}")


# if __name__ == "__main__":
#     from pprint import pprint
#     for nome, codigo in exemplo1.items():
#         parser.success = True          # reinicialização essencial!
#         lexer.lineno = 1
#         ast = parser.parse(preprocess(codigo), lexer=lexer)
#         print(f"{'✓ VÁLIDA' if parser.success else '✗ INVÁLIDA'}:  {nome}")
#         if nome == "fatorial" and parser.success:
#             pprint(ast, width=100)