class NodoAST:
    """Clase base para todos los nodos del árbol."""
    pass

# ==================
# 1. NODOS HOJA 
# ==================

class Numero(NodoAST):
    def __init__(self, valor):
        self.valor = valor

    def __repr__(self):
        return f"Numero({self.valor})"

class Identificador(NodoAST):
    def __init__(self, nombre):
        self.nombre = nombre

    def __repr__(self):
        return f"ID({self.nombre})"

# =========================
# 2. NODOS DE OPERACIÓN
# =========================
class OperacionBinaria(NodoAST):
    def __init__(self, izquierda, operador, derecha):
        self.izquierda = izquierda
        self.operador = operador
        self.derecha = derecha

    def __repr__(self):
        return f"OpBin({self.izquierda} {self.operador} {self.derecha})"

# =========================
# 3. NODOS DE VARIABLES
# =========================

class DeclaracionVar(NodoAST):
    def __init__(self, tipo, nombre, valor_inicial=None):
        self.tipo = tipo
        self.nombre = nombre
        self.valor_inicial = valor_inicial

    def __repr__(self):
        if self.valor_inicial:
            return f"Declaracion({self.tipo} {self.nombre.nombre} = {self.valor_inicial})"
        return f"Declaracion({self.tipo} {self.nombre.nombre})"

class Asignacion(NodoAST):
    def __init__(self, nombre, valor):
        self.nombre = nombre
        self.valor = valor

    def __repr__(self):
        return f"Asignacion({self.nombre.nombre} = {self.valor})"

# ==========================================
# 4. NODOS DE CONTROL DE FLUJO (Sentencias)
# ==========================================

class If(NodoAST):
    def __init__(self, condicion, bloque_verdadero, bloque_falso=None):
        self.condicion = condicion
        self.bloque_verdadero = bloque_verdadero 
        self.bloque_falso = bloque_falso

    def __repr__(self):
        if self.bloque_falso:
            return f"If({self.condicion}) {self.bloque_verdadero} Else {self.bloque_falso}"
        return f"If({self.condicion}) {self.bloque_verdadero}"

class While(NodoAST):
    def __init__(self, condicion, cuerpo):
        self.condicion = condicion
        self.cuerpo = cuerpo

    def __repr__(self):
        return f"While({self.condicion}) {self.cuerpo}"

class Return(NodoAST):
    def __init__(self, valor):
        self.valor = valor

    def __repr__(self):
        return f"Return({self.valor})"

# ==========================================
# 5. NODOS DE ESTRUCTURA (Bloques y Programa)
# ==========================================

class Bloque(NodoAST):
    def __init__(self, sentencias):
        self.sentencias = sentencias  # Lista de NodoAST

    def __repr__(self):
        return f"Bloque({self.sentencias})"

class Programa(NodoAST):
    def __init__(self, sentencias):
        self.sentencias = sentencias  # Lista de NodoAST (el nivel más alto)

    def __repr__(self):
        return f"Programa({self.sentencias})"

class Imprimir(NodoAST):
    def __init__(self, valor):
        self.valor = valor # NodoAST (lo que vamos a imprimir)

    def __repr__(self):
        return f"Imprimir({self.valor})"