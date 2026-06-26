from ast_nodos import *

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.token_actual = self.tokens[self.pos] if self.tokens else None

    def emparejar(self, tipo_esperado):
        if self.token_actual and self.token_actual['tipo'] == tipo_esperado:
            self.avanzar()
        else:
            encontrado = self.token_actual['tipo'] if self.token_actual else "FIN_DE_ARCHIVO"
            valor = self.token_actual['valor'] if self.token_actual else ""
            raise SyntaxError(f"Error Sintactico: Se esperaba '{tipo_esperado}', pero se encontro '{encontrado}' ('{valor}')")
        
    def avanzar(self):
        self.pos += 1
        if self.pos < len(self.tokens):
            self.token_actual = self.tokens[self.pos]
        else:
            self.token_actual = None

    # ---------------------------------------------------------
    # 1. ESTRUCTURA PRINCIPAL
    # ---------------------------------------------------------
    
    def parse_program(self):
        """Regla: PROGRAM -> DECLARATION"""
        sentencias = self.parse_declaration()
        if self.token_actual is not None:
            raise SyntaxError(f"Componentes fuera del flujo principal en '{self.token_actual['valor']}'")
        return Programa(sentencias)

    def parse_declaration(self):
        """Regla: DECLARATION -> VAR_DECL DECLARATION | STATEMENT DECLARATION | ε"""
        if self.token_actual is None or self.token_actual['tipo'] == 'RBRACE':
            return [] # El caso vacio

        if self.token_actual['tipo'] == 'KEYWORD' and self.token_actual['valor'] == 'int':
            nodo = self.parse_var_decl()
        else:
            nodo = self.parse_statement()

        return [nodo] + self.parse_declaration()

    # ---------------------------------------------------------
    # 2. DECLARACIONES Y SENTENCIAS
    # ---------------------------------------------------------

    def parse_var_decl(self):
        self.emparejar('KEYWORD')
        nombre_nodo = Identificador(self.token_actual['valor'])
        self.emparejar('ID')
        valor_inicial = self.parse_var_init()
        self.emparejar('SEMI')
        return DeclaracionVar('int', nombre_nodo, valor_inicial)

    def parse_var_init(self):
        if self.token_actual and self.token_actual['tipo'] == 'ASSIGN':
            self.emparejar('ASSIGN')
            return self.parse_expression()
        return None

    def parse_statement(self):
        if self.token_actual['tipo'] == 'LBRACE':
            return self.parse_block()
        elif self.token_actual['tipo'] == 'KEYWORD':
            val = self.token_actual['valor']
            if val == 'if': return self.parse_if_stmt()
            elif val == 'while': return self.parse_while_stmt()
            elif val == 'return': return self.parse_return_stmt()
            elif val == 'print': return self.parse_print_stmt()
        
        return self.parse_expr_stmt()

    def parse_expr_stmt(self):
        expr = self.parse_expression()
        self.emparejar('SEMI')
        return expr

    def parse_if_stmt(self):
        self.emparejar('KEYWORD')
        self.emparejar('LPAREN')
        cond = self.parse_expression()
        self.emparejar('RPAREN')
        bloque_verdadero = self.parse_statement()
        bloque_falso = self.parse_else_statement()
        return If(cond, bloque_verdadero, bloque_falso)

    def parse_else_statement(self):
        if self.token_actual and self.token_actual['tipo'] == 'KEYWORD' and self.token_actual['valor'] == 'else':
            self.emparejar('KEYWORD')
            return self.parse_statement()
        return None

    def parse_while_stmt(self):
        self.emparejar('KEYWORD')
        self.emparejar('LPAREN')
        cond = self.parse_expression()
        self.emparejar('RPAREN')
        cuerpo = self.parse_statement()
        return While(cond, cuerpo)

    def parse_return_stmt(self):
        self.emparejar('KEYWORD')
        expr = self.parse_expression()
        self.emparejar('SEMI')
        return Return(expr)
    
    def parse_print_stmt(self):
        """Regla: PRINT_STMT -> print EXPRESSION ;"""
        self.emparejar('KEYWORD')
        expr = self.parse_expression()
        self.emparejar('SEMI')
        return Imprimir(expr)

    def parse_block(self):
        self.emparejar('LBRACE')
        declaraciones = self.parse_declaration()
        self.emparejar('RBRACE')
        return Bloque(declaraciones)

    # --------------------------------------
    # 3. EXPRESIONES (Construccion del AST)
    # --------------------------------------

    def parse_expression(self):
        return self.parse_assignment()

    def parse_assignment(self):
        izq = self.parse_equality()
        return self.parse_assignment_opc(izq)

    def parse_assignment_opc(self, izq):
        if self.token_actual and self.token_actual['tipo'] == 'ASSIGN':
            self.emparejar('ASSIGN')
            der = self.parse_expression()
            
            if not isinstance(izq, Identificador):
                raise SyntaxError(f"El lado izquierdo de una asignacion debe ser una variable.")
            return Asignacion(izq, der)
        return izq

    def parse_equality(self):
        izq = self.parse_comparison()
        return self.parse_equality_prime(izq)

    def parse_equality_prime(self, izq):
        if self.token_actual is None: return izq
        if self.token_actual['tipo'] in ['EQ', 'NEQ']:
            op = self.token_actual['valor']
            self.emparejar(self.token_actual['tipo'])
            der = self.parse_comparison()
            nuevo_izq = OperacionBinaria(izq, op, der)
            return self.parse_equality_prime(nuevo_izq)
        return izq

    def parse_comparison(self):
        izq = self.parse_term()
        return self.parse_comparison_prime(izq)

    def parse_comparison_prime(self, izq):
        if self.token_actual is None: return izq
        if self.token_actual['tipo'] in ['GT', 'GEQ', 'LT', 'LEQ']:
            op = self.token_actual['valor']
            self.emparejar(self.token_actual['tipo'])
            der = self.parse_term()
            nuevo_izq = OperacionBinaria(izq, op, der)
            return self.parse_comparison_prime(nuevo_izq)
        return izq

    def parse_term(self):
        izq = self.parse_factor()
        return self.parse_term_prime(izq)

    def parse_term_prime(self, izq):
        if self.token_actual is None: return izq
        if self.token_actual['tipo'] in ['PLUS', 'MINUS']:
            op = self.token_actual['valor']
            self.emparejar(self.token_actual['tipo'])
            der = self.parse_factor()
            nuevo_izq = OperacionBinaria(izq, op, der)
            return self.parse_term_prime(nuevo_izq)
        return izq

    def parse_factor(self):
        izq = self.parse_primary()
        return self.parse_factor_prime(izq)

    def parse_factor_prime(self, izq):
        if self.token_actual is None: return izq
        if self.token_actual['tipo'] in ['MUL', 'DIV']:
            op = self.token_actual['valor']
            self.emparejar(self.token_actual['tipo'])
            der = self.parse_primary()
            nuevo_izq = OperacionBinaria(izq, op, der)
            return self.parse_factor_prime(nuevo_izq)
        return izq

    def parse_primary(self):
        if self.token_actual is None:
            raise SyntaxError("Se esperaba una expresion pero se alcanzo el fin del archivo.")
            
        if self.token_actual['tipo'] == 'NUMBER':
            nodo = Numero(self.token_actual['valor'])
            self.emparejar('NUMBER')
            return nodo
            
        elif self.token_actual['tipo'] == 'ID':
            nodo = Identificador(self.token_actual['valor'])
            self.emparejar('ID')
            return nodo
            
        elif self.token_actual['tipo'] == 'LPAREN':
            self.emparejar('LPAREN')
            nodo = self.parse_expression()
            self.emparejar('RPAREN')
            return nodo
            
        else:
            raise SyntaxError(f"Error Sintactico: Token inesperado en la expresion '{self.token_actual['valor']}'")