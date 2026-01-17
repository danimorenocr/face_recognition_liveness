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
            "login": "/auth/face/login"
        }
    }
