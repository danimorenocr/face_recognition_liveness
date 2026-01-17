"""
Script para verificar la conexión a PostgreSQL y crear la base de datos si no existe.
"""
import psycopg2
from psycopg2 import sql
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

def create_database():
    """Crear la base de datos si no existe"""
    
    # Conectar a postgres (base de datos por defecto)
    try:
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            user="microadmin",
            password="12345678",
            database="postgres"  # Conectar a la BD por defecto
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()
        
        # Verificar si la base de datos existe
        cursor.execute("SELECT 1 FROM pg_database WHERE datname = 'face_db'")
        exists = cursor.fetchone()
        
        if not exists:
            print("📦 Creando base de datos 'face_db'...")
            cursor.execute(sql.SQL("CREATE DATABASE {}").format(
                sql.Identifier('face_db')
            ))
            print("✅ Base de datos 'face_db' creada exitosamente")
        else:
            print("✅ Base de datos 'face_db' ya existe")
        
        cursor.close()
        conn.close()
        
        # Probar conexión a la nueva base de datos
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            user="microadmin",
            password="12345678",
            database="face_db"
        )
        print("✅ Conexión a 'face_db' exitosa")
        conn.close()
        
        return True
        
    except psycopg2.OperationalError as e:
        print(f"❌ Error de conexión a PostgreSQL:")
        print(f"   {str(e)}")
        print(f"\n⚠️  Verifica:")
        print(f"   1. PostgreSQL está corriendo en localhost:5432")
        print(f"   2. El usuario 'microadmin' existe y tiene permisos")
        print(f"   3. La contraseña es correcta")
        return False
    except Exception as e:
        print(f"❌ Error inesperado: {str(e)}")
        return False


if __name__ == "__main__":
    print("🔍 Verificando conexión a PostgreSQL...\n")
    if create_database():
        print("\n✅ Todo listo para iniciar la aplicación")
    else:
        print("\n❌ Soluciona los problemas antes de continuar")
