#include "engine.h"
#include <fstream>
#include <cstring>

// Implementación Usuario
Usuario::Usuario(const std::string& nick, const std::string& ip) : nickname(nick), ipAddress(ip) {}
Usuario::~Usuario() {}

// Implementación Jugador
Jugador::Jugador(const std::string& nick, const std::string& ip, int hp, int mode) 
    : Usuario(nick, ip), corazones(hp), modoJuego(mode) {}
bool Jugador::tienePermiso(int nivelRequerido) { return nivelRequerido <= 0; }
std::string Jugador::obtenerRol() { return "Jugador Normal"; }

// Implementación Administrador
Administrador::Administrador(const std::string& nick, const std::string& ip, int nivel) 
    : Usuario(nick, ip), nivelAcceso(nivel) {}
bool Administrador::tienePermiso(int nivelRequerido) { return nivelAcceso >= nivelRequerido; }
std::string Administrador::obtenerRol() {
    if (nivelAcceso == 1) return "Moderador";
    if (nivelAcceso == 2) return "Arquitecto";
    return "LiderHost";
}

// Funciones extern "C"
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

    bool cargarEstadoJugador(const char* nick, RegistroJugador* regOut) {
        std::ifstream archivo("jugadores.dat", std::ios::binary);
        if (!archivo.is_open()) return false;
        RegistroJugador temp;
        while (archivo.read(reinterpret_cast<char*>(&temp), sizeof(RegistroJugador))) {
            if (std::strcmp(temp.nick, nick) == 0) {
                *regOut = temp;
                archivo.close();
                return true; 
            }
        }
        archivo.close();
        return false;
    }
}
