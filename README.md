# 1. CraftPi Manager: Panel Web Híbrido para Servidor Minecraft (ARM64)

**CraftPi Manager** es un panel de administración web modular desarrollado para gestionar un servidor de Minecraft modificado (*All The Mods 10 Lite* - NeoForge) alojado en una Raspberry Pi (Arquitectura ARM64). 

**Planteamiento y Justificación (El Problema):** 
Esta idea surgió debido a lo tedioso y restrictivo que resulta utilizar servicios de hosting (como Aternos u opciones comerciales). Estas plataformas suelen ser difíciles de configurar, complicadas para instalar modpacks pesados, y centralizan el acceso a la consola en un único usuario, haciendo que la administración en equipo sea imposible. CraftPi resuelve esto ofreciendo un panel propio, sin suscripciones mensuales, con una jerarquía de roles para varios administradores y control total del hardware.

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

Para desplegar y compilar este proyecto, el entorno debe contar con los siguientes elementos:

*   **Hardware Base:** Raspberry Pi (Arquitectura `aarch64`).
*   **Almacenamiento y Refrigeración:** Un disco duro **SSD de 1TB** conectado por USB y un **chasis de aluminio con ventiladores activos** para disipar el calor bajo estrés constante. *(Nota de mejora: Si se cuenta con mayor presupuesto, se recomienda sustituir el SSD externo por un almacenamiento NVMe M.2 mediante una placa de expansión (HAT) para acelerar drásticamente la lectura de chunks).*
*   **Archivos de Juego:** Los archivos base (Server Files) se extraen directamente desde **CurseForge**, garantizando compatibilidad 100% con los modpacks elegidos.
*   **Compilador:** `g++` con soporte para **C++17** o superior.
*   **Intérprete:** Python 3.10 o superior.
*   **Dependencias de Python:**
    *   `Flask` (Framework web principal).
    *   `Werkzeug` (Librería de utilidades WSGI empleada específicamente para la seguridad en la carga de archivos, utilizando `secure_filename` para evitar vulnerabilidades de Path Traversal al subir mods o respaldos).
*   **Red (Tailscale):** Red VPN basada en WireGuard para acceso remoto sin abrir puertos en el módem (ideal para evadir CGNAT). Utilizamos la versión gratuita, la cual tiene un límite de dispositivos. Dado que la Raspberry Pi ocupa un "espacio" en la red, el servidor está pensado funcionalmente para sesiones de 3 a 4 jugadores externos simultáneos de forma segura y 100% gratuita.

---

# 4. Instrucciones de Compilación y Ejecución

**Paso Previo (Transferencia de datos):** 
Para la transferencia inicial de los *Server Files* pesados de CurseForge desde una PC con Windows hacia la Raspberry Pi, se utilizó **FileZilla** vía protocolo SFTP. Una vez establecida la base, el sistema web gestiona los archivos de forma autónoma.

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
*(Nota: En el entorno de producción real, este proceso se ejecuta de forma autónoma en segundo plano mediante el demonio nativo de Linux con el comando `systemctl start craftpi-manager.service`).*

---

# 5. Estructura de Directorios del Repositorio

El proyecto mantiene una organización modular estricta, separando el código fuente de C++, el backend de Python, la GUI y las librerías:

```text
craftpi-manager/
├── engine/                   # Código fuente C++ (Equivalente a src/engine/)
│   ├── engine.h              # Declaraciones, clases y estructuras C++ (POO)
│   ├── engine.cpp            # Implementación de la lógica de negocio y fstream
│   └── libmcengine.so        # Librería dinámica compilada (Equivalente a lib/)
├── modules/                  # Lógica operativa de Python
│   ├── cpp_bridge.py         # Interfaz nativa CTypes
│   ├── mc_control.py         # Control de procesos Linux (screen, subprocess)
│   ├── modpack_manager.py    # Algoritmos de actualización (zipfile, os)
│   ├── telemetry.py          # Lectura de hardware (/sys/class/thermal/)
│   └── world_backups.py      # Respaldo de datos (tarfile)
├── templates/                # Vistas de la aplicación (Equivalente a src/gui/)
│   ├── dashboard.html        # Panel de control principal (Jinja2)
│   └── login.html            # Interfaz de autenticación
├── static/css/               # Hojas de estilo de la interfaz gráfica
│   └── style.css             
├── app.py                    # Controlador principal Flask (Enrutador)
└── jugadores.dat             # Persistencia binaria, ignorado en Git (Equivalente a data/)
```

---

# 6. Matriz de Registro de Contribuciones

| Integrante | Usuario GitHub | Módulos bajo su responsabilidad |
| :--- | :--- | :--- |
| **Carlos Alberto Vazquez Peraza** | `@Mrlogros` | Arquitectura C++ (`engine.h/.cpp`), puente `CTypes`, Frontend (HTML/CSS) y gestión de Linux (Tailscale, bash). |
| **Juan Manuel Gaona Serrano** | `@juangaona712` | Lógica de Python (`app.py`), telemetría, sistema de backups y validación de expresiones regulares. |
| **Brandon Saúl Ruvalcaba Pérez Oliva** | `@Saul 67` | Documentación, pruebas de resiliencia (Unit Tests), control de Git y validación de seguridad de inputs. |

*(Nota interna: Edita la tabla anterior con los nombres de tus compañeros de equipo y sus usuarios antes de entregar).*

---

# 7. Verificación de Permisos de Colaborador

Se confirma explícitamente que la cuenta de correo **`p.daniel.vazquez@gmail.com`** ha sido invitada y cuenta con el rol de **Colaborador** asignado en la configuración de este repositorio privado en GitHub. Esto le otorga al profesor los privilegios completos de lectura e inspección del código fuente para la evaluación final.
