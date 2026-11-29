import datetime
import os
import shutil
import tarfile
from werkzeug.utils import secure_filename
from modules import mc_control

BACKUPS_DIR = os.path.expanduser("~/craftpi/backups/worlds")
os.makedirs(BACKUPS_DIR, exist_ok=True)


def obtener_nombre_mundo():
    """Lee level-name desde server.properties; por defecto devuelve 'world'."""
    props_path = mc_control.PROPERTIES_PATH
    if os.path.exists(props_path):
        try:
            with open(props_path, "r", encoding="utf-8", errors="ignore") as f:
                for line in f:
                    line = line.strip()
                    if line.startswith("level-name="):
                        nombre = line.split("=", 1)[1].strip()
                        if nombre:
                            return secure_filename(nombre) or nombre
        except Exception:
            pass
    return "world"


def obtener_ruta_mundo():
    return os.path.join(mc_control.MC_DIR, obtener_nombre_mundo())


def listar_respaldos_mundo():
    """Lista los archivos .tar.gz en ~/craftpi/backups/worlds ordenados del más reciente al más antiguo."""
    respaldos = []
    if os.path.exists(BACKUPS_DIR):
        for fname in os.listdir(BACKUPS_DIR):
            if fname.endswith(".tar.gz"):
                fpath = os.path.join(BACKUPS_DIR, fname)
                stat = os.stat(fpath)
                tamano_mb = round(stat.st_size / (1024 * 1024), 2)
                fecha_str = datetime.datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
                respaldos.append({
                    "nombre": fname,
                    "tamano": tamano_mb,
                    "fecha": fecha_str,
                })
    return sorted(respaldos, key=lambda x: x["nombre"], reverse=True)


def crear_respaldo_mundo():
    """Comprime la carpeta actual del mundo en ~/craftpi/backups/worlds/."""
    nombre_mundo = obtener_nombre_mundo()
    ruta_mundo = obtener_ruta_mundo()

    if not os.path.isdir(ruta_mundo):
        return False, f"No existe la carpeta del mundo '{nombre_mundo}' en {mc_control.MC_DIR}."

    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    nombre_archivo = f"{nombre_mundo}_{timestamp}.tar.gz"
    destino_tar = os.path.join(BACKUPS_DIR, nombre_archivo)

    try:
        with tarfile.open(destino_tar, "w:gz") as tar:
            tar.add(ruta_mundo, arcname=nombre_mundo)
        return True, f"Respaldo creado: {nombre_archivo}"
    except Exception as e:
        if os.path.exists(destino_tar):
            os.remove(destino_tar)
        return False, f"Error al crear respaldo del mundo: {e}"


def restaurar_respaldo_mundo(nombre_archivo):
    """Restaura un respaldo .tar.gz únicamente cuando el servidor está apagado."""
    if mc_control.esta_servidor_activo():
        return False, "Debes apagar el servidor antes de restaurar un respaldo del mundo."

    seguro = secure_filename(nombre_archivo)
    if not seguro.endswith(".tar.gz"):
        return False, "Nombre de respaldo inválido."

    ruta_tar = os.path.join(BACKUPS_DIR, seguro)
    if not os.path.exists(ruta_tar):
        return False, f"No se encontró el archivo de respaldo '{seguro}'."

    nombre_mundo = obtener_nombre_mundo()
    ruta_mundo = obtener_ruta_mundo()
    ruta_temporal = os.path.join(BACKUPS_DIR, f"_restore_tmp_{os.getpid()}")

    try:
        os.makedirs(ruta_temporal, exist_ok=True)
        with tarfile.open(ruta_tar, "r:gz") as tar:
            tar.extractall(path=ruta_temporal, filter="data")

        origen_extraido = os.path.join(ruta_temporal, nombre_mundo)
        if not os.path.isdir(origen_extraido):
            # Si el tar se creó con otro level-name, toma el primer directorio extraído
            dirs_extraidos = [
                d for d in os.listdir(ruta_temporal)
                if os.path.isdir(os.path.join(ruta_temporal, d))
            ]
            if not dirs_extraidos:
                return False, "El respaldo no contiene una carpeta de mundo válida."
            origen_extraido = os.path.join(ruta_temporal, dirs_extraidos[0])

        if os.path.exists(ruta_mundo):
            shutil.rmtree(ruta_mundo)

        shutil.move(origen_extraido, ruta_mundo)
        return True, f"Mundo restaurado desde '{seguro}'."
    except Exception as e:
        return False, f"Error al restaurar respaldo: {e}"
    finally:
        if os.path.exists(ruta_temporal):
            shutil.rmtree(ruta_temporal, ignore_errors=True)
