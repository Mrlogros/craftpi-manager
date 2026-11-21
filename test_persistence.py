import ctypes
import os

# Definición de la estructura idéntica a C++ para ctypes
class RegistroJugador(ctypes.Structure):
    _fields_ = [
        ("nick", ctypes.c_char * 32),
        ("rolId", ctypes.c_int),
        ("corazones", ctypes.c_int),
        ("modoJuego", ctypes.c_int),
        ("estaBaneado", ctypes.c_bool)
    ]

# Cargar la librería
lib_path = os.path.abspath("./libmcengine.so")
engine = ctypes.CDLL(lib_path)

# Mapear funciones
engine.guardarEstadoJugador.argtypes = [ctypes.c_char_p, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_bool]
engine.guardarEstadoJugador.restype = ctypes.c_bool

engine.cargarEstadoJugador.argtypes = [ctypes.c_char_p, ctypes.POINTER(RegistroJugador)]
engine.cargarEstadoJugador.restype = ctypes.c_bool

print("=== PRUEBA DE PERSISTENCIA BINARIA (.dat) ===")

# 1. Guardar datos de prueba
ok = engine.guardarEstadoJugador("Carlos".encode('utf-8'), 3, 20, 1, False)
print(f" Guardado en disco: {ok}")

# 2. Leer datos desde disco
datos = RegistroJugador()
encontrado = engine.cargarEstadoJugador("Carlos".encode('utf-8'), ctypes.byref(datos))

if encontrado:
    print("\n DATOS RECUPERADOS DESDE EL ARCHIVO BINARIO:")
    print(f"  - Nickname: {datos.nick.decode('utf-8')}")
    print(f"  - Rol ID: {datos.rolId}")
    print(f"  - Corazones: {datos.corazones}")
    print(f"  - Modo Juego: {datos.modoJuego}")
    print(f"  - Baneado: {datos.estaBaneado}")
else:
    print("❌ No se encontraron los datos del jugador.")
