import socket
import getpass

def iniciar_cliente():
    IP = "192.168.56.1"   # Cambiar por la IP del servidor si es remoto
    PUERTO = 5000        # Puerto definido en la consigna

    try:
        conn = socket.socket()
        conn.connect((IP, PUERTO))

        # Usuario
        usuario = input(conn.recv(1024).decode())
        conn.send(usuario.encode())

        # Contraseña (enmascarada)
        prompt = conn.recv(1024).decode()
        password = getpass.getpass(prompt)  # oculta la entrada
        conn.send(password.encode())

        # Mensaje de bienvenida
        bienvenida = conn.recv(1024).decode()
        print(bienvenida)
        
        while True:
            cmd = input()
            conn.send(cmd.encode())

            if cmd.lower() == "exit":
                print("Conexión cerrada por el cliente.")
                break

            resp = conn.recv(4096).decode()
            print(resp)

        conn.close()
    except Exception as e:
        print(f"Error de conexión: {e}")

if __name__ == "__main__":
    iniciar_cliente()

