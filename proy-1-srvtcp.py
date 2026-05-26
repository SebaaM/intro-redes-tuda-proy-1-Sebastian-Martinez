import socket
import threading
import os
import stat

# --- Configuración de usuarios válidos ---
USERS = {"sebastian": "1234", "alumno": "pass"}

# --- Texto de ayuda ---
HELP_TEXT = """
Comandos disponibles:
- ls [ruta] [-l] [-lh] : listar archivos
- pwd                  : mostrar directorio actual
- cat <archivo>        : mostrar contenido de un archivo
- mkdir <nombre>       : crear un directorio
- help                 : mostrar este menú
- exit                 : cerrar conexión
"""

# --- Funciones de comandos ---
def cmd_pwd(cwd):
    """Devuelve el directorio actual."""
    return cwd

def cmd_ls(args, cwd):
    """Lista archivos con diferentes modos (-l, -lh) y ruta opcional."""
    ruta = cwd
    modo = "simple"

    # Procesar argumentos
    for arg in args:
        if arg == "-l":
            modo = "l"
        elif arg == "-lh":
            modo = "lh"
        else:
            ruta = arg

    try:
        items = os.listdir(ruta)
        salida = []
        for item in items:
            st = os.stat(os.path.join(ruta, item))
            if modo == "simple":
                salida.append(item)
            elif modo == "l":
                salida.append(f"{stat.filemode(st.st_mode)} {st.st_size} {item}")
            elif modo == "lh":
                #calcular tamaño legible
                size = st.st_size
                if size < 1024:
                    size_str = f"{size} B"
                elif size < 1024**2:
                    size_str = f"{size/1024:.1f} KB"
                else:
                    size_str = f"{size/1024**2:.1f} MB"
                salida.append(f"{stat.filemode(st.st_mode)} {size_str} {item}")
        return "\n".join(salida)
    except Exception as e:
        return f"Error en ls: {e}"

def cmd_cat(archivo, cwd):
    """Muestra el contenido de un archivo."""
    try:
        with open(os.path.join(cwd, archivo), "r") as f:
            return f.read()
    except Exception as e:
        return f"Error al leer archivo: {e}"

def cmd_mkdir(nombre, cwd):
    """Crea un directorio en el path actual."""
    try:
        os.mkdir(os.path.join(cwd, nombre))
        return f"Directorio creado: {nombre}"
    except Exception as e:
        return f"Error al crear directorio: {e}"

# --- Función principal para atender clientes ---
def atender_cliente(conn, addr):
    print(f"[+] Conexión desde {addr}")

    # Login simple
    conn.send("Usuario: ".encode())
    usuario = conn.recv(4096).decode().strip()
    conn.send("Contraseña: ".encode())
    password = conn.recv(4096).decode().strip()

    if USERS.get(usuario) != password:
        conn.send("Credenciales inválidas. Conexión rechazada.\n".encode())
        conn.close()
        print(f"[x] Login fallido de {addr}")
        return

    cwd = os.getcwd()
    conn.send(f"Bienvenido {usuario}, shell remoto iniciado.\n".encode())
    conn.send((HELP_TEXT + "\n").encode())
    print(f"[+] Usuario {usuario} autenticado desde {addr}")

    while True:
        try:
            prompt = f"({usuario}) {cwd}> "
            conn.send(prompt.encode())
            data = conn.recv(4096).decode().strip()
            if not data:
                break

            partes = data.split()
            comando = partes[0].lower()
            args = partes[1:]

            # --- Interpretación de comandos ---
            if comando == "exit":
                print(f"[-] {usuario}@{addr} cerró sesión")
                break
            elif comando == "pwd":
                resp = cmd_pwd(cwd)
            elif comando == "ls":
                resp = cmd_ls(args, cwd)
            elif comando == "cat" and args:
                resp = cmd_cat(args[0], cwd)
            elif comando == "mkdir" and args:
                resp = cmd_mkdir(args[0], cwd)
            elif comando == "help":
                resp = HELP_TEXT
            else:
                resp = f"Comando no reconocido: {data}"

            conn.send((resp + "\n").encode())

        except Exception as e:
            conn.send(f"Error: {e}\n".encode())
            break

    conn.close()
    print(f"[x] Conexión cerrada con {addr}")

# --- Inicialización del servidor ---
def iniciar_servidor():
    srv = socket.socket()
    srv.bind(("0.0.0.0", 5000))
    srv.listen(5)
    print("[Servidor] Escuchando en puerto 5000...")

    while True:
        conn, addr = srv.accept()
        hilo = threading.Thread(target=atender_cliente, args=(conn, addr))
        hilo.start()

if __name__ == "__main__":
    iniciar_servidor()
