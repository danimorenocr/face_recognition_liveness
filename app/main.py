# INICIAR APP
# CARGAR CONFIGURACIÓN
# INICIALIZAR FaceMesh UNA SOLA VEZ
# REGISTRAR RUTAS
# LEVANTAR SERVIDOR

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.face_validation import router as face_validation_router
from app.routes.face_routes import router as face_router
from app.routes.auth_routes import router as auth_router
from app.services.face_mesh_service import FaceMeshService
from app.database.connection import init_db
from app.services.consul_service import get_consul_service
import asyncio
import os

app = FastAPI(
    title="Face Liveness & Biometric Auth API",
    description="Sistema completo de detección de liveness facial y autenticación biométrica",
    version="1.0.0"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción, especifica los dominios permitidos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 🔥 inicializar modelo UNA sola vez
face_mesh_service = FaceMeshService()

app.state.face_mesh = face_mesh_service

# Task para heartbeat de Consul
async def consul_heartbeat_task():
    """Tarea en background para enviar heartbeats a Consul"""
    consul = get_consul_service()
    while True:
        await asyncio.sleep(5)  # Heartbeat cada 5 segundos
        consul.send_heartbeat()

# Inicializar base de datos (crear tablas)
@app.on_event("startup")
async def startup_event():
    """
    Ejecutar al iniciar la aplicación.
    Crea las tablas en PostgreSQL si no existen.
    """
    print("🚀 Iniciando aplicación...")
    print("📊 Inicializando base de datos...")
    init_db()
    print("✅ Base de datos inicializada")
    
    # Registrar en Consul
    if os.getenv("DISCOVERY_MODE") == "consul":
        print("🔗 Registrando servicio en Consul...")
        consul = get_consul_service()
        if consul.register():
            # Iniciar heartbeat task
            asyncio.create_task(consul_heartbeat_task())
            print("💚 Heartbeat de Consul iniciado")
        else:
            print("⚠️ No se pudo registrar en Consul, continuando sin service discovery")
    else:
        print(f"ℹ️ Consul registration skipped (DISCOVERY_MODE={os.getenv('DISCOVERY_MODE')})")

@app.on_event("shutdown")
async def shutdown_event():
    """Ejecutar al cerrar la aplicación"""
    print("🛑 Cerrando aplicación...")
    if os.getenv("DISCOVERY_MODE") == "consul":
        consul = get_consul_service()
        consul.deregister()

# Registrar routers
app.include_router(face_validation_router, prefix="/api/v1", tags=["Legacy"])
app.include_router(face_router, prefix="/face", tags=["Liveness Detection"])
app.include_router(auth_router, prefix="/auth/face", tags=["Biometric Auth"])


@app.get("/")
async def root():
    return {
        "message": "Face Liveness & Biometric Auth API",
        "version": "1.0.0",
        "endpoints": {
            "liveness": "/face/validate-liveness",
            "register": "/auth/face/register",
            "login": "/auth/face/login",
            "detect": "/face/detect"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint para Consul y monitoreo"""
    return {
        "status": "healthy",
        "service": "liveness-service",
        "version": "1.0.0"
    }
