# INICIAR APP
# CARGAR CONFIGURACIÓN
# INICIALIZAR FaceMesh UNA SOLA VEZ
# REGISTRAR RUTAS
# LEVANTAR SERVIDOR

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.face_validation import router as face_validation_router
from app.routes.face_routes import router as face_router
from app.services.face_mesh_service import FaceMeshService

app = FastAPI(title="Face Liveness API")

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

app.include_router(face_validation_router, prefix="/api/v1")
app.include_router(face_router, prefix="/face")
