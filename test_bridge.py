import ctypes
import os

# 1. Cargar la librería compartida compilada en C++
lib_path = os.path.abspath("./libmcengine.so")
engine = ctypes.CDLL(lib_path)

# 2. Definir los tipos de argumentos y tipo de retorno de la función C++
# bool verificarPermisoUsuario(const char* nick, int rolId, int nivelComando)
engine.verificarPermisoUsuario.argtypes = [ctypes.c_char_p, ctypes.c_int, ctypes.c_int]
engine.verificarPermisoUsuario.restype = ctypes.c_bool

def evaluar_accion(usuario, rol_id, nivel_comando, descripcion_accion):
    # Convertir el string de Python a bytes para pasarlo como const char* a C++
    nick_bytes = usuario.encode('utf-8')
    
    # Invocación directa a la función compilada en C++
    permitido = engine.verificarPermisoUsuario(nick_bytes, rol_id, nivel_comando)
    
    resultado = "✅ PERMITIDO" if permitido else "❌ DENEGADO"
    print(f"[{resultado}] Usuario: '{usuario}' | Rol ID: {rol_id} | Acción: '{descripcion_accion}' (Nivel req: {nivel_comando})")

print("=== PRUEBA DE ENLACE NATIVO PYTHON <-> C++ (ctypes) ===\n")

# Pruebas con diferentes roles:
# Rol 0 = Jugador Normal | Rol 1 = Moderador | Rol 2 = Arquitecto | Rol 3 = LiderHost
evaluar_accion("Steve", 0, 0, "Escribir en el chat")
evaluar_accion("Steve", 0, 2, "Subir un Mod al servidor")
evaluar_accion("Saul_Mod", 1, 1, "Expulsar/Banear usuario")
evaluar_accion("Juan_Arquitecto", 2, 2, "Acceder a carpeta de Mods")
evaluar_accion("Carlos_Lider", 3, 3, "Reiniciar el servidor")
