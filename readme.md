# Proyecto: Shell Remoto Multihilo

## Introducción

Este proyecto implementa un servidor TCP multihilo en Python que actúa como un intérprete de comandos remoto limitado.  
El cliente se conecta al servidor y puede ejecutar operaciones básicas de gestión de archivos, como listar directorios, mostrar el directorio actual, leer archivos y crear nuevos directorios.

Se incluye un sistema de **login** con usuario y contraseña, un comando de ayuda (`help`) y soporte para parámetros en el comando `ls`.

---

## Comunicación con sockets

La comunicación se implementa con la librería estándar `socket` de Python:

- El **servidor** crea un socket TCP, lo asocia a un puerto (5000) y se pone en escucha (`listen`).
- El **cliente** crea un socket TCP y se conecta a la IP y puerto del servidor.
- Una vez establecida la conexión, ambos intercambian mensajes de texto mediante `send()` y `recv()`.

---

## Gestión de hilos en el servidor

El servidor utiliza la librería `threading` para atender múltiples clientes en simultáneo:

- Cada vez que un cliente se conecta, se crea un **nuevo hilo** que ejecuta la función `atender_cliente`.
- Esto permite manejar hasta 5 clientes concurrentes sin bloquear la ejecución de otros.
- Cada hilo mantiene su propio ciclo de recepción de comandos y envío de respuestas.

---

## Comandos soportados

- `ls [ruta] [-l] [-lh]` → listar archivos en el directorio actual o en una ruta específica.
  - `ls` → listado simple.
  - `ls -l` → listado detallado con permisos y tamaño.
  - `ls -lh` → listado detallado con tamaños legibles (KB, MB).
- `pwd` → mostrar el directorio actual.
- `cat <archivo>` → mostrar el contenido de un archivo.
- `mkdir <nombre>` → crear un directorio en el path actual.
- `help` → mostrar menú de ayuda con todos los comandos disponibles.
- `exit` → cerrar la conexión del cliente.

---

## Ejecución

### Servidor

```bash
python proy-1-srvtcp.py
```

### Cliente

```bash
python proy-1-clitcp.py
```

### Explicación del flujo

1. El **cliente** envía usuario y contraseña.
2. El **servidor** valida las credenciales.
   - Si son incorrectas → conexión rechazada.
   - Si son correctas → se crea un hilo para atender al cliente.
3. El cliente envía comandos (`pwd`, `ls`, `cat`, `mkdir`, `help`, `exit`).
4. El servidor interpreta el comando y ejecuta la operación correspondiente.
5. El resultado se envía de vuelta al cliente.
6. El ciclo continúa hasta que el cliente ejecuta `exit`.
