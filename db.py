import sqlite3
from datetime import datetime

def conectar():
    conn = sqlite3.connect("taller.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS vehiculos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patente TEXT UNIQUE,
            duenio TEXT,
            vehiculo TEXT,
            falla TEXT,
            email TEXT,
            fecha_ingreso TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            estado TEXT DEFAULT 'En taller'
        )
    """)
    conn.commit()
    return conn, cursor

def buscar_vehiculo(patente):
    conn, cursor = conectar()
    cursor.execute("SELECT * FROM vehiculos WHERE patente=?", (patente,))
    data = cursor.fetchone()
    conn.close()
    return data

def agregar_vehiculo(patente, duenio, vehiculo, falla, email):
    try:
        conn, cursor = conectar()
        cursor.execute("""
            INSERT INTO vehiculos (patente, duenio, vehiculo, falla, email)
            VALUES (?, ?, ?, ?, ?)
        """, (patente, duenio, vehiculo, falla, email))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        print("⚠️ La patente ya existe en la base de datos")
        return False
    except Exception as e:
        print(f"❌ Error al agregar vehículo: {e}")
        return False

def listar_vehiculos():
    """Listar todos los vehículos en taller"""
    conn, cursor = conectar()
    cursor.execute("SELECT patente, duenio, vehiculo, estado FROM vehiculos ORDER BY fecha_ingreso DESC")
    data = cursor.fetchall()
    conn.close()
    return data

def actualizar_estado(patente, nuevo_estado):
    """Actualizar estado del vehículo"""
    conn, cursor = conectar()
    cursor.execute("UPDATE vehiculos SET estado=? WHERE patente=?", (nuevo_estado, patente))
    conn.commit()
    conn.close()

def buscar_por_email(email):
    """Buscar vehículos por email del dueño"""
    conn, cursor = conectar()
    cursor.execute("SELECT * FROM vehiculos WHERE email=?", (email,))
    data = cursor.fetchall()
    conn.close()
    return data