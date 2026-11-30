from flask import Flask, render_template, request, redirect, url_for, session
from modules import cpp_bridge, telemetry, mc_control, world_backups, modpack_manager

app = Flask(__name__)
app.secret_key = 'clave_secreta_craftpi'
app.config['MAX_CONTENT_LENGTH'] = 2 * 1024 * 1024 * 1024  # Límite de 2 GB para Server Packs
HOST_PASSWORD = "craftpiadmin"

ROLES = {0: "Jugador Normal", 1: "Moderador", 2: "Arquitecto", 3: "LíderHost"}


def render_dashboard(**kwargs):
    online = mc_control.esta_servidor_activo()
    logs = mc_control.leer_ultimos_logs() if session.get('user') else ""
    ip = telemetry.obtener_ip_tailscale()
    telem = telemetry.obtener_telemetria() if session.get('user') else {}
    motd = mc_control.leer_motd() if session.get('user') else ""
    jugadores = mc_control.obtener_jugadores_conectados() if session.get('user') else []
    respaldos = world_backups.listar_respaldos_mundo() if session.get('user') else []
    mundo_actual = world_backups.obtener_nombre_mundo() if session.get('user') else "world"
    return render_template(
        'dashboard.html',
        online=online,
        logs=logs,
        server_ip=ip,
        telemetria=telem,
        motd_actual=motd,
        jugadores_conectados=jugadores,
        respaldos_mundo=respaldos,
        mundo_actual=mundo_actual,
        **kwargs
    )


@app.route('/')
def home():
    if not session.get('user'):
        return render_template('login.html')
    return render_dashboard()


@app.route('/login', methods=['POST'])
def login():
    username = request.form.get('username')
    rol_id = int(request.form.get('rol_id', 0))
    password = request.form.get('password', '')

    if rol_id in [2, 3] and password != HOST_PASSWORD:
        return render_template('login.html', login_error="❌ Contraseña incorrecta para perfil administrativo.")

    session['user'] = username
    session['rol_id'] = rol_id
    session['rol_nombre'] = ROLES.get(rol_id, "Desconocido")

    cpp_bridge.guardar_estado(username, rol_id)
    return redirect(url_for('home'))


@app.route('/enviar_comando', methods=['POST'])
def enviar_comando():
    user = session.get('user', 'Invitado')
    rol_id = session.get('rol_id', 0)
    comando = request.form.get('comando', '')

    if cpp_bridge.verificar_permiso(user, rol_id, 1):
        if mc_control.esta_servidor_activo():
            mc_control.enviar_comando_mc(comando)
            msg, ok = f"✅ Comando '{comando}' enviado a la consola.", True
        else:
            msg, ok = "❌ No se pudo enviar: Servidor apagado.", False
    else:
        msg, ok = "❌ Permiso denegado por Motor C++: Se requiere rol Moderador (Nivel 1).", False

    return render_dashboard(msg=msg, ok=ok)


@app.route('/guardar_motd', methods=['POST'])
def guardar_motd():
    user, rol_id = session.get('user', ''), session.get('rol_id', 0)
    nuevo_motd = request.form.get('motd', '')

    if cpp_bridge.verificar_permiso(user, rol_id, 2):
        if mc_control.guardar_motd(nuevo_motd):
            msg, ok = f"✅ MOTD actualizado a: '{nuevo_motd}'", True
        else:
            msg, ok = "❌ Error al actualizar server.properties.", False
    else:
        msg, ok = "❌ Permiso denegado por Motor C++: Se requiere rol Arquitecto (Nivel 2) o superior.", False

    return render_dashboard(msg=msg, ok=ok)


@app.route('/subir_icono', methods=['POST'])
def subir_icono():
    user, rol_id = session.get('user', ''), session.get('rol_id', 0)

    if cpp_bridge.verificar_permiso(user, rol_id, 2):
        if 'icon_file' in request.files and mc_control.guardar_icono_servidor(request.files['icon_file']):
            msg, ok = "✅ Ícono 'server-icon.png' actualizado correctamente.", True
        else:
            msg, ok = "❌ Archivo inválido. Debe ser una imagen formato .png", False
    else:
        msg, ok = "❌ Permiso denegado por Motor C++: Se requiere rol Arquitecto (Nivel 2) o superior.", False

    return render_dashboard(msg=msg, ok=ok)


@app.route('/crear_respaldo_mundo', methods=['POST'])
def crear_respaldo_mundo():
    user, rol_id = session.get('user', ''), session.get('rol_id', 0)
    if cpp_bridge.verificar_permiso(user, rol_id, 2):
        exito, detalle = world_backups.crear_respaldo_mundo()
        msg = f"✅ {detalle}" if exito else f"❌ {detalle}"
        return render_dashboard(msg=msg, ok=exito)
    return render_dashboard(msg="❌ Permiso denegado por Motor C++: Se requiere rol Arquitecto (Nivel 2) o superior.", ok=False)


@app.route('/restaurar_respaldo_mundo', methods=['POST'])
def restaurar_respaldo_mundo():
    user, rol_id = session.get('user', ''), session.get('rol_id', 0)
    if cpp_bridge.verificar_permiso(user, rol_id, 2):
        archivo = request.form.get('backup_file', '')
        exito, detalle = world_backups.restaurar_respaldo_mundo(archivo)
        msg = f"✅ {detalle}" if exito else f"❌ {detalle}"
        return render_dashboard(msg=msg, ok=exito)
    return render_dashboard(msg="❌ Permiso denegado por Motor C++: Se requiere rol Arquitecto (Nivel 2) o superior.", ok=False)


@app.route('/actualizar_modpack', methods=['POST'])
def actualizar_modpack():
    user, rol_id = session.get('user', ''), session.get('rol_id', 0)
    if cpp_bridge.verificar_permiso(user, rol_id, 3):
        archivo_zip = request.files.get('modpack_zip')
        exito, detalle = modpack_manager.actualizar_modpack_desde_zip(archivo_zip)
        msg = f"✅ {detalle}" if exito else f"❌ {detalle}"
        return render_dashboard(msg=msg, ok=exito)
    return render_dashboard(msg="❌ Permiso denegado por Motor C++: Se requiere rol LíderHost (Nivel 3).", ok=False)


@app.route('/gestionar_mods')
def gestionar_mods():
    user = session.get('user', 'Invitado')
    rol_id = session.get('rol_id', 0)

    if cpp_bridge.verificar_permiso(user, rol_id, 2):
        lista = mc_control.listar_mods()
        return render_dashboard(ver_mods=True, lista_mods=lista, msg="✅ Conexión a /mods/ establecida por Motor C++.", ok=True)

    return render_dashboard(msg="❌ Permiso denegado por C++: Se requiere rol Arquitecto (Nivel 2).", ok=False)


@app.route('/subir_mod', methods=['POST'])
def subir_mod():
    if cpp_bridge.verificar_permiso(session.get('user', ''), session.get('rol_id', 0), 2):
        if 'file' in request.files:
            mc_control.guardar_mod(request.files['file'])
    return redirect(url_for('gestionar_mods'))


@app.route('/eliminar_mod', methods=['POST'])
def eliminar_mod():
    if cpp_bridge.verificar_permiso(session.get('user', ''), session.get('rol_id', 0), 2):
        filename = request.form.get('filename', '')
        mc_control.eliminar_mod(filename)
    return redirect(url_for('gestionar_mods'))


@app.route('/iniciar_servidor', methods=['POST'])
def route_iniciar():
    user, rol_id = session.get('user', ''), session.get('rol_id', 0)
    if cpp_bridge.verificar_permiso(user, rol_id, 3):
        mc_control.iniciar_servidor_mc()
        msg, ok = "✅ Inicializando servidor Neoforge...", True
    else:
        msg, ok = "❌ Se requiere perfil LíderHost para encender el servidor.", False
    return render_dashboard(msg=msg, ok=ok)


@app.route('/detener_servidor', methods=['POST'])
def route_detener():
    user, rol_id = session.get('user', ''), session.get('rol_id', 0)
    if cpp_bridge.verificar_permiso(user, rol_id, 3):
        mc_control.detener_servidor_mc()
        msg, ok = "✅ Deteniendo proceso del servidor...", True
    else:
        msg, ok = "❌ Se requiere perfil LíderHost para apagar el servidor.", False
    return render_dashboard(msg=msg, ok=ok)


@app.route('/consultar_estado')
def consultar_estado():
    estado = cpp_bridge.cargar_estado(session.get('user', ''))
    return render_dashboard(estado_datos=estado)


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
