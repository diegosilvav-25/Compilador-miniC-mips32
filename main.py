from escanerF import escanear
from parser import Parser
from generador import GeneradorMIPS

def compilar():
    nombre_archivo = "codigo.txt"
    
    print("=======================================")
    print("      COMPILADOR MINI-C INICIADO       ")
    print("=======================================\n")
    
    # FASE 0: LECTURA DEL CODIGO FUENTE
    try:
        with open(nombre_archivo, 'r') as archivo:
            codigo_fuente = archivo.read()
    except FileNotFoundError:
        print(f"Error: No se encontro el archivo '{nombre_archivo}'.")
        return

    # FASE 1: ANALISIS LEXICO
    print("-> Iniciando Analisis Lexico")
    try:
        lista_de_tokens = escanear(codigo_fuente)
        print("Tokens generados correctamente.\n")
    except RuntimeError as error_lexico:
        print(f"   [FALLO] {error_lexico}")
        return

    # FASE 2: ANALISIS SINTACTICO Y CONSTRUCCION DEL AST
    print("-> Iniciando Analisis Sintactico y construccion del AST")
    mi_parser = Parser(lista_de_tokens)
    
    try:
        arbol_ast = mi_parser.parse_program()
        
        print("Analisis Sintactico finalizado sin errores.\n")
        
        print("=======================================")
        print("       ARBOL DE SINTAXIS ABSTRACTA     ")
        print("=======================================")
        print(arbol_ast)
        
        # FASE 3: GENERACION DE CODIGO
        print("\n-> Iniciando Generacion de Codigo MIPS32")
        generador = GeneradorMIPS(arbol_ast)
        codigo_ensamblador = generador.generar()

        # Guardamos el resultado en un archivo físico
        nombre_salida = "salida.asm"
        with open(nombre_salida, "w") as f:
            f.write(codigo_ensamblador)
            
        print(f"Archivo ensamblador generado exitosamente: '{nombre_salida}'")
        
    except SyntaxError as error_sintactico:
        print(f"\n   [FALLO] {error_sintactico}")
        print("=======================================")
        print(" COMPILACION ABORTADA POR ERRORES      ")
        print("=======================================")

if __name__ == "__main__":
    compilar()