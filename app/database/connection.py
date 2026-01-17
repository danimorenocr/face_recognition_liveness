from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
import sys

# Crear engine con configuración específica para Windows
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    echo=False
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """
    Dependency para obtener sesión de base de datos.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    Crear todas las tablas en la base de datos.
    """
    try:
        # Probar conexión
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
            conn.commit()
            print("✅ Conexión a PostgreSQL exitosa")
        
        # Crear tablas
        Base.metadata.create_all(bind=engine)
        print("✅ Tablas creadas/verificadas correctamente")
    except Exception as e:
        print(f"❌ Error al conectar a la base de datos:")
        print(f"   {str(e)}")
        print(f"\n⚠️  Verifica:")
        print(f"   1. PostgreSQL está corriendo")
        print(f"   2. La base de datos 'face_db' existe")
        print(f"   3. Las credenciales en .env son correctas")
        print(f"   4. DATABASE_URL actual: {settings.DATABASE_URL}")
        print(f"\n💡 La base de datos ya está creada. El problema está en la configuración.")
        print(f"   Ejecuta: python setup_db.py")
        sys.exit(1)
