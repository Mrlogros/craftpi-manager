import ctypes
import os

# Definición de la estructura binaria C++
class RegistroJugador(ctypes.Structure):
    _fields_ = [
        ("nick", ctypes.c_char * 32),
        ("rolId", ctypes.c_int),
        ("corazones", ctypes.c_int),
        ("modoJuego", ctypes.c_int),
        ("estaBaneado", ctypes.c_bool)
    ]

# Cargar la librería compartida desde la subcarpeta engine
LIB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "../engine/libmcengine.so"))
engine = ctypes.CDLL(LIB_PATH)

engine.verificarPermisoUsuario.argtypes = [ctypes.c_char_p, ctypes.c_int, ctypes.c_int]
engine.verificarPermisoUsuario.restype = ctypes.c_bool

engine.guardarEstadoJugador.argtypes = [ctypes.c_char_p, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_bool]
engine.guardarEstadoJugador.restype = ctypes.c_bool

engine.cargarEstadoJugador.argtypes = [ctypes.c_char_p, ctypes.POINTER(RegistroJugador)]
engine.cargarEstadoJugador.restype = ctypes.c_bool

def verificar_permiso(user, rol_id, nivel_req):
    return engine.verificarPermisoUsuario(user.encode('utf-8'), rol_id, nivel_req)

def guardar_estado(user, rol_id, hp=20, mode=0, banned=False):
    return engine.guardarEstadoJugador(user.encode('utf-8'), rol_id, hp, mode, banned)

def cargar_estado(user):
    datos = RegistroJugador()
    encontrado = engine.cargarEstadoJugador(user.encode('utf-8'), ctypes.byref(datos))
    if encontrado:
        return {
            'nick': datos.nick.decode('utf-8'),
            'rolId': datos.rolId,
            'corazones': datos.corazones,
            'modoJuego': datos.modoJuego,
            'estaBaneado': "Sí" if datos.estaBaneado else "No"
        }
    return None
