import os
import subprocess

def obtener_ip_tailscale():
    try:
        res = subprocess.run(["tailscale", "ip", "-4"], capture_output=True, text=True)
        ip = res.stdout.strip()
        if ip:
            return ip
    except Exception:
        pass
    return "100.108.108.26"

def obtener_telemetria():
    temp = "N/A"
    try:
        if os.path.exists('/sys/class/thermal/thermal_zone0/temp'):
            with open('/sys/class/thermal/thermal_zone0/temp', 'r') as f:
                temp = f"{round(float(f.read().strip()) / 1000.0, 1)} °C"
    except Exception:
        pass

    ram_uso = "N/A"
    try:
        res = subprocess.run(["free", "-m"], capture_output=True, text=True)
        lines = res.stdout.splitlines()
        if len(lines) >= 2:
            parts = lines[1].split()
            total, used = int(parts[1]), int(parts[2])
            ram_uso = f"{used} MB / {total} MB ({round((used/total)*100, 1)}%)"
    except Exception:
        pass

    disco_uso = "N/A"
    try:
        st = os.statvfs('/')
        total_g = (st.f_blocks * st.f_frsize) / (1024**3)
        free_g = (st.f_bavail * st.f_frsize) / (1024**3)
        used_g = total_g - free_g
        disco_uso = f"{round(used_g, 1)} GB / {round(total_g, 1)} GB ({round((used_g/total_g)*100, 1)}%)"
    except Exception:
        pass

    return {"temp": temp, "ram": ram_uso, "disco": disco_uso}
