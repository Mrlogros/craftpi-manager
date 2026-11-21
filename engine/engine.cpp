#include <iostream>
#include <fstream>
#include <string>
#include <cstring>

// Estructura C-compatible para guardar directamente en disco (binario)
struct RegistroJugador {
    char nick[32];
    int rolId;
    int corazones;
    int modoJuego;
    bool estaBaneado;
};

// 1. CLASE BASE ABSTRACTA
class Usuario {
protected:
    std::string nickname;
    std::string ipAddress;

public:
    Usuario(const std::string& nick, const std::string& ip) 
        : nickname(nick), ipAddress(ip) {}
    
    virtual ~Usuario() {}

    virtual bool tienePermiso(int nivelRequerido) = 0;
    virtual std::string obtenerRol() = 0;
};

// 2. SUBCLASE JUGADOR
class Jugador : public Usuario {
protected:
    int corazones;
    int modoJuego;

public:
    Jugador(const std::string& nick, const std::string& ip, int hp = 20, int mode = 0) 
        : Usuario(nick, ip), corazones(hp), modoJuego(mode) {}

    bool tienePermiso(int nivelRequerido) override {
        return nivelRequerido <= 0;
    }

    std::string obtenerRol() override {
        return "Jugador Normal";
    }
};

// 3. SUBCLASE ADMINISTRADOR
class Administrador : public Usuario {
protected:
    int nivelAcceso;

public:
    Administrador(const std::string& nick, const std::string& ip, int nivel) 
        : Usuario(nick, ip), nivelAcceso(nivel) {}

    bool tienePermiso(int nivelRequerido) override {
        return nivelAcceso >= nivelRequerido;
    }

    std::string obtenerRol() override {
        if (nivelAcceso == 1) return "Moderador";
        if (nivelAcceso == 2) return "Arquitecto";
        return "LiderHost";
    }
};

// 4. INTERFAZ EXTERN "C" PARA CTYPES (PYTHON)
extern "C" {

    bool verificarPermisoUsuario(const char* nick, int rolId, int nivelComando) {
        Usuario* user = nullptr;

        if (rolId == 0) {
            user = new Jugador(nick, "127.0.0.1");
        } else {
            user = new Administrador(nick, "127.0.0.1", rolId);
        }

        bool concedido = user->tienePermiso(nivelComando);
        delete user;
        return concedido;
    }

    // --- FUNCIONES DE PERSISTENCIA BINARIA --- //

    // Guardar o actualizar un jugador en el archivo binario 'jugadores.dat'
    bool guardarEstadoJugador(const char* nick, int rolId, int corazones, int modoJuego, bool estaBaneado) {
        RegistroJugador reg;
        std::memset(&reg, 0, sizeof(RegistroJugador));
        std::strncpy(reg.nick, nick, sizeof(reg.nick) - 1);
        reg.rolId = rolId;
        reg.corazones = corazones;
        reg.modoJuego = modoJuego;
        reg.estaBaneado = estaBaneado;

        std::ofstream archivo("jugadores.dat", std::ios::binary | std::ios::app);
        if (!archivo.is_open()) return false;

        archivo.write(reinterpret_cast<const char*>(&reg), sizeof(RegistroJugador));
        archivo.close();
        return true;
    }

    // Cargar los datos de un jugador desde el archivo binario
    bool cargarEstadoJugador(const char* nick, RegistroJugador* regOut) {
        std::ifstream archivo("jugadores.dat", std::ios::binary);
        if (!archivo.is_open()) return false;

        RegistroJugador temp;
        while (archivo.read(reinterpret_cast<char*>(&temp), sizeof(RegistroJugador))) {
            if (std::strcmp(temp.nick, nick) == 0) {
                *regOut = temp;
                archivo.close();
                return true; // Encontrado
            }
        }

        archivo.close();
        return false; // No encontrado
    }
}
