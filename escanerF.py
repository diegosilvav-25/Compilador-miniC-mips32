import re
def escanear(codigo_fuente):
    reglas = [
        # 1. Palabras reservadas
        ('KEYWORD', r'\b(int|if|else|while|return|print)\b'),
        
        # 2. Operadores Relacionales
        ('EQ',      r'=='),
        ('NEQ',     r'!='),
        ('LEQ',     r'<='),
        ('GEQ',     r'>='),
        
        # 3. Operadores Relacionales
        ('LT',      r'<'),
        ('GT',      r'>'),
        
        # 4. Asignación
        ('ASSIGN',  r'='),
        
        # 5. Operadores Aritméticos desglosados
        ('PLUS',    r'\+'),
        ('MINUS',   r'-'),
        ('MUL',     r'\*'),
        ('DIV',     r'/'),
        
        # 6. Símbolos de agrupación y fin de sentencia
        ('SEMI',    r';'),
        ('LPAREN',  r'\('),
        ('RPAREN',  r'\)'),
        ('LBRACE',  r'\{'),
        ('RBRACE',  r'\}'),
        
        # 7. Identificadores y Números
        ('ID',      r'[a-zA-Z_][a-zA-Z0-9_]*'),
        ('NUMBER',  r'\d+'),
        
        # 8. Ignorar espacios y control de errores
        ('SKIP',    r'[ \t\n]+'),
        ('ERROR',   r'.'),
    ]
    
    patron_general = '|'.join(f'(?P<{nombre}>{patron})' for nombre, patron in reglas)
    tokens = []
    
    for coincidencia in re.finditer(patron_general, codigo_fuente):
        tipo_token = coincidencia.lastgroup
        valor_token = coincidencia.group(tipo_token)
        
        if tipo_token == 'SKIP':
            continue
        elif tipo_token == 'ERROR':
            raise RuntimeError(f"Error lexico: Caracter inesperado '{valor_token}'")
            
        tokens.append({'tipo': tipo_token, 'valor': valor_token})
        
    return tokens