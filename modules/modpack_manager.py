import os
import shutil
import stat
import tempfile
import zipfile
from werkzeug.utils import secure_filename
from modules import mc_control, world_backups

CARPETAS_MODPACK = [
    "mods",
    "config",
    "defaultconfigs",
    "kubejs",
    "patchouli_books",
    "libraries",
]

ARCHIVOS_PROTEGIDOS = {
    "server.properties",
    "eula.txt",
    "ops.json",
    "whitelist.json",
    "banned-ips.json",
    "banned-players.json",
    "usercache.json",
    "usernamecache.json",
    "server-icon.png",
}


def _encontrar_raiz_server_pack(base_dir):
    """Detecta la carpeta raíz real del Server Pack dentro del ZIP extraído."""
    indicadores = {"mods", "config", "startserver.sh", "run.sh"}
    for root, dirs, files in os.walk(base_dir):
        elementos = set(dirs) | set(files)
        if elementos & indicadores:
            return root
    return base_dir


def actualizar_modpack_desde_zip(file_obj):
    """Actualiza los archivos del modpack actual conservando el mundo y configuraciones."""
    if mc_control.esta_servidor_activo():
        return False, "Debes apagar el servidor antes de actualizar el modpack."

    if not file_obj or not file_obj.filename.lower().endswith(".zip"):
        return False, "Archivo inválido. Debes subir el Server Pack en formato .zip."

    # 1. Respaldo preventivo automático del mundo
    ok_backup, msg_backup = world_backups.crear_respaldo_mundo()
    if not ok_backup:
        return False, f"Abortado porque falló el respaldo previo del mundo: {msg_backup}"

    mc_dir = mc_control.MC_DIR
    nombre_mundo = world_backups.obtener_nombre_mundo()
    tmp_dir = tempfile.mkdtemp(prefix="craftpi_update_")
    zip_path = os.path.join(tmp_dir, secure_filename(file_obj.filename) or "serverpack.zip")

    try:
        file_obj.save(zip_path)

        extract_dir = os.path.join(tmp_dir, "extracted")
        os.makedirs(extract_dir, exist_ok=True)
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(extract_dir)

        origen_pack = _encontrar_raiz_server_pack(extract_dir)

        # 2. Limpiar carpetas anteriores del modpack (sin tocar world/)
        for carpeta in CARPETAS_MODPACK:
            destino_carpeta = os.path.join(mc_dir, carpeta)
            if os.path.exists(destino_carpeta):
                shutil.rmtree(destino_carpeta)

        # 3. Copiar nuevos directorios y archivos del Server Pack
        for item in os.listdir(origen_pack):
            if item == nombre_mundo or item in ARCHIVOS_PROTEGIDOS:
                continue

            src = os.path.join(origen_pack, item)
            dst = os.path.join(mc_dir, item)

            if os.path.isdir(src):
                if os.path.exists(dst):
                    shutil.rmtree(dst)
                shutil.copytree(src, dst)
            else:
                shutil.copy2(src, dst)
                if item.endswith(".sh"):
                    st = os.stat(dst)
                    os.chmod(dst, st.st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

        os.makedirs(mc_control.MODS_DIR, exist_ok=True)
        return True, f"Modpack actualizado con éxito ({msg_backup})."
    except zipfile.BadZipFile:
        return False, "El archivo subido está dañado o no es un ZIP válido."
    except Exception as e:
        return False, f"Error durante la actualización del modpack: {e}"
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)
