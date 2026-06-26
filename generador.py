from ast_nodos import *

class GeneradorMIPS:
    def __init__(self, arbol_ast):
        self.arbol = arbol_ast
        self.seccion_datos = []
        self.seccion_codigo = []
        self.contador_temporales = 0  
        self.contador_etiquetas = 0
        self.tabla_simbolos = set()

    # ==========================================
    # GESTION DE REGISTROS TEMPORALES
    # ==========================================
    def obtener_temporal(self):
        if self.contador_temporales > 9:
            raise Exception("Error del Compilador: Nos quedamos sin registros temporales")
        registro = f"$t{self.contador_temporales}"
        self.contador_temporales += 1
        return registro

    def liberar_temporal(self):
        if self.contador_temporales > 0:
            self.contador_temporales -= 1

    # ==========================================
    # METODO PRINCIPAL
    # ==========================================
    def generar(self):
        self.seccion_datos.append(".data")
        self.seccion_datos.append('    nueva_linea: .asciiz "\\n"')
        
        self.seccion_codigo.append(".text")
        self.seccion_codigo.append(".globl main")
        self.seccion_codigo.append("main:")

        self.visitar(self.arbol)

        self.seccion_codigo.append("\n    # --- FIN DEL PROGRAMA ---")
        self.seccion_codigo.append("    li $v0, 10")
        self.seccion_codigo.append("    syscall")

        return "\n".join(self.seccion_datos) + "\n\n" + "\n".join(self.seccion_codigo)

    # ==========================================
    # ENRUTADOR PRINCIPAL (Recorrido Preorden)
    # ==========================================
    def visitar(self, nodo):
        if isinstance(nodo, Programa): return self.visitar_Programa(nodo)
        elif isinstance(nodo, Numero): return self.visitar_Numero(nodo)
        elif isinstance(nodo, Identificador): return self.visitar_Identificador(nodo)
        elif isinstance(nodo, OperacionBinaria): return self.visitar_OperacionBinaria(nodo)
        elif isinstance(nodo, Imprimir): return self.visitar_Imprimir(nodo)
        elif isinstance(nodo, DeclaracionVar): return self.visitar_DeclaracionVar(nodo)
        elif isinstance(nodo, Asignacion): return self.visitar_Asignacion(nodo)
        elif isinstance(nodo, If): return self.visitar_If(nodo)
        elif isinstance(nodo, While): return self.visitar_While(nodo)
        elif isinstance(nodo, Bloque): return self.visitar_Bloque(nodo)
        else:
            print(f"Advertencia: Nodo no soportado aún -> {type(nodo).__name__}")

    # ==========================================
    # FUNCIONES DE TRADUCCION
    # ==========================================
    def visitar_Programa(self, nodo):
        for sentencia in nodo.sentencias:
            self.visitar(sentencia)
            self.contador_temporales = 0  

    def visitar_Bloque(self, nodo):
        for sentencia in nodo.sentencias:
            self.visitar(sentencia)
            self.contador_temporales = 0

    def visitar_Numero(self, nodo):
        registro = self.obtener_temporal()
        self.seccion_codigo.append(f"    li {registro}, {nodo.valor}")
        return registro 

    def visitar_Identificador(self, nodo):
        nombre_var = nodo.nombre
        if nombre_var not in self.tabla_simbolos:
            raise Exception(f"Error Semántico: La variable '{nombre_var}' no ha sido declarada.")
            
        registro = self.obtener_temporal()
        self.seccion_codigo.append(f"    lw {registro}, var_{nombre_var}")
        return registro

    def visitar_OperacionBinaria(self, nodo):
        reg_izq = self.visitar(nodo.izquierda)
        reg_der = self.visitar(nodo.derecha)

        # Matemáticas
        if nodo.operador == '+':
            self.seccion_codigo.append(f"    add {reg_izq}, {reg_izq}, {reg_der}")
        elif nodo.operador == '-':
            self.seccion_codigo.append(f"    sub {reg_izq}, {reg_izq}, {reg_der}")
        elif nodo.operador == '*':
            self.seccion_codigo.append(f"    mult {reg_izq}, {reg_der}")
            self.seccion_codigo.append(f"    mflo {reg_izq}")
        elif nodo.operador == '/':
            self.seccion_codigo.append(f"    div {reg_izq}, {reg_der}")
            self.seccion_codigo.append(f"    mflo {reg_izq}")
            
        # Operadores Relacionales (Retornan 1 si es verdad, 0 si es falso)
        elif nodo.operador == '==':
            self.seccion_codigo.append(f"    seq {reg_izq}, {reg_izq}, {reg_der}")
        elif nodo.operador == '!=':
            self.seccion_codigo.append(f"    sne {reg_izq}, {reg_izq}, {reg_der}")
        elif nodo.operador == '>':
            self.seccion_codigo.append(f"    sgt {reg_izq}, {reg_izq}, {reg_der}")
        elif nodo.operador == '>=':
            self.seccion_codigo.append(f"    sge {reg_izq}, {reg_izq}, {reg_der}")
        elif nodo.operador == '<':
            self.seccion_codigo.append(f"    slt {reg_izq}, {reg_izq}, {reg_der}")
        elif nodo.operador == '<=':
            self.seccion_codigo.append(f"    sle {reg_izq}, {reg_izq}, {reg_der}")
        
        self.liberar_temporal()
        return reg_izq

    # TRADUCCIÓN DEL CONDICIONAL IF/ELSE
    def visitar_If(self, nodo):
        etiqueta_falso = f"L_FALSO_{self.contador_etiquetas}"
        etiqueta_fin = f"L_FIN_IF_{self.contador_etiquetas}"
        self.contador_etiquetas += 1

        self.seccion_codigo.append(f"\n    # --- INICIO IF ---")
        # Evaluamos la condición
        reg_cond = self.visitar(nodo.condicion)
        
        # Si la condición es 0 (Falso), saltamos al bloque Else (o al fin si no hay Else)
        self.seccion_codigo.append(f"    beqz {reg_cond}, {etiqueta_falso}")
        self.liberar_temporal() # Ya usamos la condición, liberamos el registro

        # Si no saltó, ejecutamos el bloque Verdadero
        self.visitar(nodo.bloque_verdadero)
        self.seccion_codigo.append(f"    j {etiqueta_fin}  # Salto para evitar el else")

        # Etiqueta del bloque Falso
        self.seccion_codigo.append(f"{etiqueta_falso}:")
        if nodo.bloque_falso:
            self.visitar(nodo.bloque_falso)

        # Etiqueta del final
        self.seccion_codigo.append(f"{etiqueta_fin}:")
        self.seccion_codigo.append(f"    # --- FIN IF ---")

    # TRADUCCIÓN DEL CICLO WHILE ---
    def visitar_While(self, nodo):
        etiqueta_inicio = f"L_WHILE_INICIO_{self.contador_etiquetas}"
        etiqueta_fin = f"L_WHILE_FIN_{self.contador_etiquetas}"
        self.contador_etiquetas += 1

        self.seccion_codigo.append(f"\n    # --- INICIO WHILE ---")
        self.seccion_codigo.append(f"{etiqueta_inicio}:")

        # Evaluamos la condición en cada vuelta
        reg_cond = self.visitar(nodo.condicion)
        
        # Si la condición es 0 (Falso), rompemos el ciclo saltando al final
        self.seccion_codigo.append(f"    beqz {reg_cond}, {etiqueta_fin}")
        self.liberar_temporal()

        # Ejecutamos el cuerpo del ciclo
        self.visitar(nodo.cuerpo)
        
        # Saltamos de regreso arriba para evaluar de nuevo
        self.seccion_codigo.append(f"    j {etiqueta_inicio}")

        # Etiqueta de salida del ciclo
        self.seccion_codigo.append(f"{etiqueta_fin}:")
        self.seccion_codigo.append(f"    # --- FIN WHILE ---")

    def visitar_Imprimir(self, nodo):
        registro_resultado = self.visitar(nodo.valor)
        self.seccion_codigo.append("    # Imprimir")
        self.seccion_codigo.append("    li $v0, 1")
        self.seccion_codigo.append(f"    move $a0, {registro_resultado}")
        self.seccion_codigo.append("    syscall")
        self.seccion_codigo.append("    li $v0, 4")
        self.seccion_codigo.append("    la $a0, nueva_linea")
        self.seccion_codigo.append("    syscall")

    def visitar_DeclaracionVar(self, nodo): 
        nombre_var = nodo.nombre.nombre
        if nombre_var in self.tabla_simbolos:
            raise Exception(f"Error Semántico: La variable '{nombre_var}' ya existe.")
        self.tabla_simbolos.add(nombre_var)
        self.seccion_datos.append(f"    var_{nombre_var}: .word 0")
        if nodo.valor_inicial:
            registro_valor = self.visitar(nodo.valor_inicial)
            self.seccion_codigo.append(f"    sw {registro_valor}, var_{nombre_var}")
            self.liberar_temporal()
            
    def visitar_Asignacion(self, nodo): 
        nombre_var = nodo.nombre.nombre
        if nombre_var not in self.tabla_simbolos:
            raise Exception(f"Error Semántico: Variable no declarada '{nombre_var}'.")
        registro_valor = self.visitar(nodo.valor)
        self.seccion_codigo.append(f"    sw {registro_valor}, var_{nombre_var}")
        self.liberar_temporal()