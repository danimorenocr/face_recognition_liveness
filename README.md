# 🔐 Face Liveness & Biometric Authentication API

Sistema completo de detección de liveness facial y autenticación biométrica usando MediaPipe + InsightFace.

## ✨ Características

- ✅ **Detección de rostro** con MediaPipe Face Mesh (468 landmarks)
- ✅ **Liveness Detection** multi-señal:
  - 👁️ Detección de parpadeo (EAR - Eye Aspect Ratio)
  - 🔄 Movimiento de cabeza (micro-movimientos)
  - 📏 Profundidad 3D (eje Z)
  - ⏱️ Coherencia temporal
- ✅ **Registro biométrico** con embeddings (InsightFace ArcFace)
- ✅ **Autenticación facial** por similitud de coseno
- ✅ **Sin almacenar fotos** - solo embeddings de 512 dimensiones
- ✅ **PostgreSQL** para persistencia
- ✅ **Performance** < 300ms (CPU friendly)

## 🏗️ Arquitectura

```
Frontend (Cámara Web)
    ↓ (múltiples frames)
Backend FastAPI
    ↓
MediaPipe Face Mesh → Landmarks
    ↓
Liveness Detection → 4 señales
    ↓
InsightFace → Embedding (512D)
    ↓
PostgreSQL → Comparación
```

## 📋 Requisitos

- Python 3.9+
- PostgreSQL 12+
- Cámara web

## 🚀 Instalación

### 1. **Clonar el repositorio**
```bash
git clone https://github.com/danimorenocr/face_recognition_liveness.git
cd face_recognition_liveness
```

### 2. **Crear entorno virtual**
```bash
python -m venv .venv
```

### 3. **Activar entorno virtual**

**Windows:**
```bash
.venv\Scripts\activate
```

**Linux/Mac:**
```bash
source .venv/bin/activate
```

### 4. **Instalar dependencias**
```bash
pip install -r requirements.txt
```

### 5. **Configurar PostgreSQL**

**Opción A: Instalación local**
```bash
# Instalar PostgreSQL (Windows)
# Descargar desde: https://www.postgresql.org/download/windows/

# Crear base de datos
psql -U postgres
CREATE DATABASE face_auth;
\q
```

**Opción B: Docker**
```bash
docker run --name postgres-face \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=face_auth \
  -p 5432:5432 \
  -d postgres:15
```

### 6. **Configurar variables de entorno**
```bash
# Copiar archivo de ejemplo
cp .env.example .env

# Editar .env con tu configuración
# DATABASE_URL=postgresql://postgres:postgres@localhost/face_auth
```

### 7. **Iniciar el servidor**
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

El servidor estará corriendo en: `http://localhost:8000`

### 8. **Abrir el frontend**

**Opción A: Doble clic**
- Abrir el archivo `index.html` en tu navegador

**Opción B: Desde la terminal**
```bash
# Windows
start index.html

# Linux
xdg-open index.html

# Mac
open index.html
```

### 9. **Verificar instalación**
```bash
# Verificar que el servidor está corriendo
curl http://localhost:8000

# Ver documentación interactiva
# Abrir en navegador: http://localhost:8000/docs
```

## 🎯 Uso

### Opción 1: Usando el Frontend (Recomendado)

1. **Abrir** `index.html` en tu navegador
2. **Clic** en "Iniciar Cámara"
3. **Centra** tu rostro en el óvalo
4. **Clic** en "Validar Liveness"
5. Durante la captura: **parpadea y mueve ligeramente la cabeza**
6. Ver resultados en pantalla

### Opción 2: Usando la API directamente

**Con curl (Windows PowerShell):**
```powershell
# 1. Capturar imagen de tu cámara y guardarla como frame1.jpg, frame2.jpg, etc.

# 2. Validar Liveness
$frames = @()
1..5 | ForEach-Object {
    $frames += [System.Net.Http.MultipartFormDataContent]::new()
    $frames[-1].Add([System.Net.Http.StreamContent]::new([System.IO.File]::OpenRead("frame$_.jpg")), "frames", "frame$_.jpg")
}

Invoke-RestMethod -Uri "http://localhost:8000/face/validate-liveness" -Method Post -Body $frames
```

**Con Python:**
```python
import requests

# Validar liveness con múltiples frames
files = [
    ('frames', open('frame1.jpg', 'rb')),
    ('frames', open('frame2.jpg', 'rb')),
    ('frames', open('frame3.jpg', 'rb'))
]

response = requests.post(
    'http://localhost:8000/face/validate-liveness',
    files=files
)

print(response.json())
```

### Opción 3: Endpoints de Autenticación Biométrica

**Registrar un usuario:**
```python
import requests
import uuid

user_id = str(uuid.uuid4())
files = [
    ('frames', open('frame1.jpg', 'rb')),
    ('frames', open('frame2.jpg', 'rb')),
    ('frames', open('frame3.jpg', 'rb'))
]

response = requests.post(
    'http://localhost:8000/auth/face/register',
    data={'user_id': user_id},
    files=files
)

print(response.json())
# {'status': 'registered', 'user_id': '...', 'biometric_id': '...'}
```

**Login facial:**
```python
import requests

files = [
    ('frames', open('frame1.jpg', 'rb')),
    ('frames', open('frame2.jpg', 'rb')),
    ('frames', open('frame3.jpg', 'rb'))
]

response = requests.post(
    'http://localhost:8000/auth/face/login',
    files=files
)

print(response.json())
# {'authenticated': True, 'user_id': '...', 'score': 0.87}
```

### Iniciar el servidor

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Abrir el frontend

Abre `index.html` en tu navegador o accede a:
```
http://localhost:8000
```

## 📡 Endpoints

### 1. Detección de rostro simple
```http
POST /face/detect
Content-Type: multipart/form-data

file: imagen.jpg
```

**Respuesta:**
```json
{
  "is_face": true,
  "landmarks": [...]
}
```

### 2. Validación de Liveness
```http
POST /face/validate-liveness
Content-Type: multipart/form-data

frames: [imagen1.jpg, imagen2.jpg, ...]
```

**Respuesta:**
```json
{
  "is_live": true,
  "frames_processed": 5,
  "signals": {
    "blink": true,
    "head_movement": true,
    "depth": 0.023,
    "temporal": true,
    "avg_ear": 0.27
  }
}
```

### 3. Registro biométrico
```http
POST /auth/face/register
Content-Type: multipart/form-data

user_id: "123e4567-e89b-12d3-a456-426614174000"
frames: [imagen1.jpg, imagen2.jpg, ...]
```

**Respuesta:**
```json
{
  "status": "registered",
  "user_id": "123e4567-e89b-12d3-a456-426614174000",
  "biometric_id": "789e4567-e89b-12d3-a456-426614174001"
}
```

### 4. Login biométrico
```http
POST /auth/face/login
Content-Type: multipart/form-data

frames: [imagen1.jpg, imagen2.jpg, ...]
```

**Respuesta:**
```json
{
  "authenticated": true,
  "user_id": "123e4567-e89b-12d3-a456-426614174000",
  "score": 0.87,
  "confidence": "high"
}
```

## 🧠 Algoritmos

### Eye Aspect Ratio (EAR)
```
EAR = (|p2-p6| + |p3-p5|) / (2 * |p1-p4|)

Ojo abierto → EAR ≈ 0.25 - 0.30
Ojo cerrado → EAR < 0.20
```

### Similitud de Coseno
```python
similarity = dot(embedding_a, embedding_b) / (norm(a) * norm(b))

≥ 0.65 → Misma persona
< 0.65 → Persona diferente
```

## ⏱️ Performance

| Componente | Tiempo |
|------------|--------|
| Landmarks (MediaPipe) | ~80 ms |
| Liveness Detection | ~60 ms |
| Embedding (InsightFace) | ~120 ms |
| Comparación DB | ~5 ms |
| **TOTAL** | **~265 ms** |

## 🗄️ Base de Datos

### Tabla: face_biometrics
```sql
CREATE TABLE face_biometrics (
    id UUID PRIMARY KEY,
    user_id UUID NOT NULL,
    embedding FLOAT4[] NOT NULL,
    created_at TIMESTAMP DEFAULT now(),
    active BOOLEAN DEFAULT true
);

CREATE INDEX idx_user_id ON face_biometrics(user_id);
CREATE INDEX idx_active ON face_biometrics(active);
```

## 📁 Estructura del Proyecto

```
face-liveness-backend/
├── app/
│   ├── main.py                          # FastAPI app
│   ├── api/
│   │   └── v1/
│   │       └── face_validation.py       # Endpoints legacy
│   ├── core/
│   │   ├── config.py                    # Configuración
│   │   └── logger.py                    # Logging
│   ├── database/
│   │   ├── models.py                    # Modelos SQLAlchemy
│   │   └── connection.py                # Conexión PostgreSQL
│   ├── models/
│   │   ├── face_landmarker.task         # Modelo MediaPipe
│   │   └── response_models.py           # Schemas Pydantic
│   ├── routes/
│   │   ├── face_routes.py               # Endpoints liveness
│   │   └── auth_routes.py               # Endpoints auth
│   ├── services/
│   │   ├── face_mesh_service.py         # MediaPipe landmarks
│   │   ├── liveness_service.py          # Detección parpadeo
│   │   ├── head_movement_service.py     # Detección movimiento
│   │   ├── depth_service.py             # Profundidad 3D
│   │   ├── temporal_service.py          # Coherencia temporal
│   │   ├── face_embedding_service.py    # InsightFace embeddings
│   │   └── scoring_service.py           # Cálculo scores
│   └── utils/
│       ├── image_utils.py               # Procesamiento imágenes
│       ├── landmarks_utils.py           # Utilidades landmarks
│       └── time_utils.py                # Utilidades tiempo
├── index.html                           # Frontend demo
├── requirements.txt                     # Dependencias
├── Dockerfile                           # Docker image
└── README.md                            # Este archivo
```

## 🔒 Seguridad

- ✅ No se almacenan fotos, solo embeddings
- ✅ Liveness obligatorio para registro y login
- ✅ Validación multi-señal anti-spoofing
- ✅ Threshold configurable para autenticación
- ✅ CORS configurado
- ✅ Validación de entrada con Pydantic

## 🛠️ Tecnologías

- **FastAPI** - Framework web async
- **MediaPipe** - Detección facial y landmarks
- **InsightFace** - Embeddings faciales (ArcFace)
- **PostgreSQL** - Base de datos
- **SQLAlchemy** - ORM
- **OpenCV** - Procesamiento de imágenes
- **NumPy** - Cálculos numéricos

## 📝 Licencia

MIT

## 👤 Autor

**Daniel Moreno**
- GitHub: [@danimorenocr](https://github.com/danimorenocr)

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Fork el proyecto
2. Crea una rama (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📞 Soporte

Si tienes alguna pregunta, abre un issue en el repositorio.