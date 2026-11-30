#ifndef ENGINE_H
#define ENGINE_H
#include <string>

// Estructura binaria
struct RegistroJugador {
    char nick[32];
    int rolId;
    int corazones;
    int modoJuego;
    bool estaBaneado;
};

// Clase Base Abstracta
class Usuario {
protected:
    std::string nickname;
    std::string ipAddress;
public:
    Usuario(const std::string& nick, const std::string& ip);
    virtual ~Usuario();
    virtual bool tienePermiso(int nivelRequerido) = 0;
    virtual std::string obtenerRol() = 0;
};

// Subclase Jugador
class Jugador : public Usuario {
protected:
    int corazones;
    int modoJuego;
public:
    Jugador(const std::string& nick, const std::string& ip, int hp = 20, int mode = 0);
    bool tienePermiso(int nivelRequerido) override;
    std::string obtenerRol() override;
};

// Subclase Administrador
class Administrador : public Usuario {
protected:
    int nivelAcceso;
public:
    Administrador(const std::string& nick, const std::string& ip, int nivel);
    bool tienePermiso(int nivelRequerido) override;
    std::string obtenerRol() override;
};

// Firmas CTypes
extern "C" {
    bool verificarPermisoUsuario(const char* nick, int rolId, int nivelComando);
    bool guardarEstadoJugador(const char* nick, int rolId, int corazones, int modoJuego, bool estaBaneado);
    bool cargarEstadoJugador(const char* nick, RegistroJugador* regOut);
}

#endif
