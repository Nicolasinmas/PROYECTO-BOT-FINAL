import sqlite3

# Conectarse a la base de datos
conn = sqlite3.connect("usuarios.db")
cursor = conn.cursor()

# Mostrar todos los usuarios y metas completadas
cursor.execute("SELECT * FROM usuarios")
usuarios = cursor.fetchall()

if usuarios:
    for u in usuarios:
        print(f"Usuario: {u[0]}, Metas completadas: {u[1]}")
else:
    print("No hay usuarios registrados.")

# Cerrar conexión
conn.close()