import os
import re
import subprocess
import time
from werkzeug.utils import secure_filename

MC_DIR = os.path.expanduser("~/craftpi/minecraft/Server-Files-1.0.0/Server-Files-1.0.0")
MODS_DIR = os.path.join(MC_DIR, "mods")
LOG_PATH = os.path.join(MC_DIR, "logs", "latest.log")
PROPERTIES_PATH = os.path.join(MC_DIR, "server.properties")
ICON_PATH = os.path.join(MC_DIR, "server-icon.png")

os.makedirs(MODS_DIR, exist_ok=True)


def esta_servidor_activo():
    res = subprocess.run(["screen", "-ls"], capture_output=True, text=True)
    if "minecraft" in res.stdout:
        return True
    res_ps = subprocess.run(["pgrep", "-f", "neoforge"], capture_output=True, text=True)
    return len(res_ps.stdout.strip()) > 0


def iniciar_servidor_mc():
    if not esta_servidor_activo():
        cmd = f"cd {MC_DIR} && screen -dmS minecraft ./startserver.sh"
        subprocess.Popen(cmd, shell=True)


def detener_servidor_mc():
    if esta_servidor_activo():
        # 1. Envía 'stop' con \r (Enter) para guardar el mundo si ya terminó de cargar
        subprocess.run("screen -S minecraft -X stuff 'stop\r'", shell=True)
        time.sleep(5)

        # 2. Cierra la sesión screen para evitar que startserver.sh lo reinicie en bucle
        subprocess.run(["screen", "-S", "minecraft", "-X", "quit"], capture_output=True)

        # 3. Si seguía cargando mods y no respondió a 'stop', fuerza el cierre de Java
        subprocess.run(["pkill", "-f", "neoforge"], capture_output=True)
        subprocess.run(["pkill", "-f", "java"], capture_output=True)


def enviar_comando_mc(comando):
    if esta_servidor_activo() and comando:
        cmd = comando.strip()
        if cmd.startswith('/'):
            cmd = cmd[1:]
        cmd_escaped = cmd.replace("'", "'\\''")
        subprocess.run(f"screen -S minecraft -X stuff '{cmd_escaped}\\n'", shell=True)
        return True
    return False


def leer_ultimos_logs(num_lineas=35):
    if os.path.exists(LOG_PATH):
        try:
            with open(LOG_PATH, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
                return "".join(lines[-num_lineas:])
        except Exception as e:
            return f"Error leyendo logs: {e}"
    return "No se ha encontrado el archivo de log."


def listar_mods():
    archivos = []
    if os.path.exists(MODS_DIR):
        for f in os.listdir(MODS_DIR):
            if f.endswith('.jar'):
                fpath = os.path.join(MODS_DIR, f)
                size_mb = round(os.path.getsize(fpath) / (1024 * 1024), 2)
                archivos.append({'nombre': f, 'tamano': size_mb})
    return sorted(archivos, key=lambda x: x['nombre'].lower())


def guardar_mod(file_obj):
    if file_obj and file_obj.filename.endswith('.jar'):
        filename = secure_filename(file_obj.filename)
        file_obj.save(os.path.join(MODS_DIR, filename))


def eliminar_mod(filename):
    filename = secure_filename(filename)
    filepath = os.path.join(MODS_DIR, filename)
    if os.path.exists(filepath):
        os.remove(filepath)


def leer_motd():
    """Lee el mensaje del día actual desde server.properties."""
    if os.path.exists(PROPERTIES_PATH):
        try:
            with open(PROPERTIES_PATH, 'r', encoding='utf-8', errors='ignore') as f:
                for line in f:
                    if line.startswith('motd='):
                        return line.split('=', 1)[1].strip()
        except Exception:
            pass
    return "¡Servidor CraftPi activo!"


def guardar_motd(nuevo_motd):
    """Actualiza la línea motd en el archivo server.properties."""
    if os.path.exists(PROPERTIES_PATH):
        try:
            with open(PROPERTIES_PATH, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()

            motd_encontrado = False
            with open(PROPERTIES_PATH, 'w', encoding='utf-8') as f:
                for line in lines:
                    if line.startswith('motd='):
                        f.write(f"motd={nuevo_motd}\n")
                        motd_encontrado = True
                    else:
                        f.write(line)
                if not motd_encontrado:
                    f.write(f"\nmotd={nuevo_motd}\n")
            return True
        except Exception:
            return False
    return False


def guardar_icono_servidor(file_obj):
    """Guarda la imagen subida como server-icon.png en la raíz del servidor."""
    if file_obj and file_obj.filename.lower().endswith('.png'):
        try:
            file_obj.save(ICON_PATH)
            return True
        except Exception:
            return False
    return False


def obtener_jugadores_conectados():
    """Devuelve la lista ordenada de usernames conectados actualmente según logs/latest.log."""
    if not esta_servidor_activo() or not os.path.exists(LOG_PATH):
        return []

    conectados = set()
    patron_join = re.compile(r":\s+([A-Za-z0-9_]{3,16})\s+joined the game\b")
    patron_left = re.compile(r":\s+([A-Za-z0-9_]{3,16})\s+left the game\b")

    try:
        with open(LOG_PATH, "r", encoding="utf-8", errors="ignore") as f:
            for linea in f:
                m_join = patron_join.search(linea)
                if m_join:
                    conectados.add(m_join.group(1))
                    continue

                m_left = patron_left.search(linea)
                if m_left:
                    conectados.discard(m_left.group(1))
    except Exception:
        return []

    return sorted(conectados, key=str.lower)
