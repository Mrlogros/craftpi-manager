# 1. CraftPi Manager: Panel Web Híbrido para Servidor Minecraft (ARM64)

**CraftPi Manager** es un panel de administración web modular desarrollado para gestionar un servidor de Minecraft modificado (*All The Mods 10 Lite* - NeoForge) alojado en una Raspberry Pi (Arquitectura ARM64). El propósito del proyecto es eliminar la dependencia de servicios de hosting comerciales y la necesidad de accesos SSH constantes para tareas administrativas. Su campo de aplicación es la administración remota de servidores dedicados a través de una red VPN (Tailscale), ofreciendo una solución de ingeniería que combina la accesibilidad de una GUI en **Python (Flask)** con la seguridad, el rendimiento y el control de bajo nivel de **C++**.

---

# 2. Arquitectura del Sistema y Diagrama UML

El sistema implementa una **Arquitectura Híbrida**. Python sirve como enrutador web y operador de comandos del sistema operativo (Linux), mientras que el núcleo de C++ valida las reglas de negocio (RBAC) y gestiona la persistencia de datos en memoria binaria. La comunicación entre ambos entornos se logra mediante la interfaz nativa `CTypes`.

### Diagrama UML de Clases (Motor C++) y Flujo CTypes

```mermaid
classDiagram
    class Usuario {
        <<Abstract>>
        # string nickname
        # string ipAddress
        + Usuario(nick: string, ip: string)
        + ~Usuario()
        + tienePermiso(nivelRequerido: int)* bool
        + obtenerRol()* string
    }

    class Jugador {
        # int corazones
        # int modoJuego
        + Jugador(nick: string, ip: string, hp: int, mode: int)
        + tienePermiso(nivelRequerido: int) bool
        + obtenerRol() string
    }

    class Administrador {
        # int nivelAcceso
        + Administrador(nick: string, ip: string, nivel: int)
        + tienePermiso(nivelRequerido: int) bool
        + obtenerRol() string
    }

    class RegistroJugador {
        <<struct>>
        + char[32] nick
        + int rolId
        + int corazones
        + int modoJuego
        + bool estaBaneado
    }

    Usuario <|-- Jugador : Hereda
    Usuario <|-- Administrador : Hereda
    Administrador ..> RegistroJugador : Persiste en binario

    %% Flujo CTypes
    class CTypes_Bridge {
        <<Python wrapper>>
        + verificarPermisoUsuario(nick, rolId, nivelComando)
        + guardarEstadoJugador(...)
        + cargarEstadoJugador(...)
    }

    CTypes_Bridge --> Usuario : Interfaz extern "C"
```

---

# 3. Requisitos del Sistema

Para desplegar y compilar este proyecto, el entorno debe contar con:

*   **Hardware:** Raspberry Pi (o entorno Linux) con arquitectura `aarch64` o `x86_64`.
*   **Compilador:** `g++` con soporte para **C++17** o superior.
*   **Intérprete:** Python 3.10 o superior.
*   **Dependencias de Python (Paquetes requeridos):**
    *   `Flask` (Framework web).
    *   `Werkzeug` (Seguridad y utilidades HTTP).
*   **Red:** `Tailscale` (para acceso remoto seguro mediante VPN).

---

# 4. Instrucciones de Compilación y Ejecución

Para iniciar el sistema desde cero, siga estos comandos exactos en la terminal del servidor:

**1. Compilar la librería dinámica (Shared Object - SO) desde el código fuente C++:**

```bash
cd ~/craftpi/manager/engine
g++ -fPIC -shared -O3 engine.cpp -o libmcengine.so
```

**2. Iniciar la Interfaz Web (Backend Flask / Python):**

```bash
cd ~/craftpi/manager
python3 app.py
```

*(Nota: En producción, el entorno se ejecuta de forma autónoma mediante el demonio de Linux `systemctl start craftpi-manager.service`).*

---

# 5. Estructura de Directorios del Repositorio

El proyecto mantiene una organización modular estricta separando el código fuente de backend, la GUI y las librerías:

```text
craftpi-manager/
├── engine/                   # Equivalente a src/engine/cpp y src/engine/include
│   ├── engine.h              # Declaraciones, clases y estructuras C++ (POO)
│   ├── engine.cpp            # Implementación de la lógica de negocio y fstream
│   └── libmcengine.so        # Equivalente a lib/ (Librería dinámica compilada)
├── modules/                  # Lógica operativa de Python
│   ├── cpp_bridge.py         # Interfaz nativa CTypes
│   ├── mc_control.py         # Control de procesos Linux (screen, subprocess)
│   ├── modpack_manager.py    # Algoritmos de actualización (zipfile, os)
│   ├── telemetry.py          # Lectura de hardware (/sys/class/thermal/)
│   └── world_backups.py      # Respaldo de datos (tarfile)
├── templates/                # Equivalente a src/gui/ (Vistas de la aplicación)
│   ├── dashboard.html        # Panel de control principal (Jinja2)
│   └── login.html            # Interfaz de autenticación
├── static/css/               # Hojas de estilo de la interfaz gráfica
│   └── style.css             
├── app.py                    # Controlador principal Flask (Enrutador)
└── jugadores.dat             # Equivalente a data/ (Persistencia binaria, ignorado en Git)
```

---

# 6. Matriz de Registro de Contribuciones

| Integrante | Usuario GitHub | Módulos bajo su responsabilidad |
| :--- | :--- | :--- |
| **Carlos Alberto Vazquez Peraza** | `@Mrlogros` | Arquitectura C++ (`engine.h/.cpp`), puente `CTypes`, Frontend (HTML/CSS) y gestión de Linux (Tailscale, bash). |
| **Juan Manuel Gaona Serrano** | `@juangaona712` | Lógica de Python (`app.py`), telemetría, sistema de backups y validación de expresiones regulares. |
| **Brandon Saúl Ruvalcaba Pérez Oliva** | `@Saul 67` | Documentación, pruebas de resiliencia (Unit Tests), control de Git y validación de seguridad de inputs. |

*(Nota: Editar esta tabla con los integrantes exactos de tu equipo).*

---

# 7. Verificación de Permisos de Colaborador

Se confirma explícitamente que la cuenta de correo **`p.daniel.vazquez@gmail.com`** ha sido invitada y cuenta con el rol de **Colaborador** asignado en la configuración de este repositorio privado en GitHub, otorgándole privilegios completos de lectura e inspección del código fuente para su evaluación.
