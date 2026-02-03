# 🔐 Face Liveness & Biometric Authentication API

Sistema completo de detección de liveness facial y autenticación biométrica usando MediaPipe + InsightFace con visualización en tiempo real de 468 landmarks.

## ✨ Características

- ✅ **Detección de rostro** con MediaPipe Face Mesh (468 landmarks)
- ✅ **Visualización en tiempo real** de landmarks faciales (puntos blancos)
- ✅ **Liveness Detection** multi-señal optimizada:
  - 👁️ Detección de parpadeo (EAR - Eye Aspect Ratio) con umbrales flexibles
  - 🔄 Movimiento de cabeza (micro-movimientos sensibles)
  - 📏 Profundidad 3D (eje Z) con umbral reducido
  - ⏱️ Coherencia temporal flexible (50% de checks)
- ✅ **Registro biométrico** con embeddings (InsightFace ArcFace)
- ✅ **Autenticación facial** por similitud de coseno
- ✅ **Sin almacenar fotos** - solo embeddings de 512 dimensiones
- ✅ **PostgreSQL** para persistencia
- ✅ **Performance** < 300ms (CPU friendly)
- ✅ **Indicador visual EAR** en tiempo real (ABIERTO/CERRADO/MEDIO)

## 🏗️ Arquitectura

```
Frontend (Cámara Web + Canvas Overlay)
    ↓ (tracking cada 200ms + captura 5 frames)
Backend FastAPI
    ↓
MediaPipe Face Mesh → 468 Landmarks
    ↓
Liveness Detection → 4 señales
    ↓
InsightFace → Embedding (512D)
    ↓
PostgreSQL → Comparación
```

## 🎯 Umbrales de Liveness (Optimizados)

### Parpadeo (EAR)
- **Ojo cerrado:** EAR < 0.25 (ampliado para mayor sensibilidad)
- **Ojo abierto:** EAR > 0.28 (margen cómodo)
- **Detección:** Secuencia abierto → cerrado → abierto

### Movimiento de Cabeza
- **Umbral:** 0.0015 (muy sensible para detectar micro-movimientos)
- **Medición:** Cambio en posición de la nariz (dx/dy)

### Profundidad (Depth)
- **Umbral:** 0.005 (reducido de 0.01 para mayor flexibilidad)
- **Medición:** Variación en eje Z entre nariz y ojos

### Coherencia Temporal
- **Umbral:** 50% de frames válidos (antes era 100%)
- **Medición:** Variación entre frames consecutivos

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
source .venv\Scripts\activate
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
3. **Observar** los 468 landmarks dibujados en blanco en tiempo real
4. **Ver indicador EAR** en pantalla:
   - 🟢 **ABIERTO** (EAR > 0.28)
   - 🔴 **CERRADO** (EAR < 0.25)
   - 🟡 **MEDIO** (entre 0.25 y 0.28)

#### **Registro de Usuario:**
1. Clic en **"Registrar Usuario"**
2. Durante 2.5 segundos: **parpadea 1-2 veces de forma CLARA** y **mueve ligeramente la cabeza**
3. El sistema generará un UUID automáticamente
4. Verás tu `user_id` y `biometric_id` en pantalla

#### **Login Facial:**
1. Clic en **"Login Facial"**
2. Durante 2.5 segundos: **parpadea 1-2 veces COMPLETO** y **mueve la cabeza**
3. El sistema comparará con todos los registros
4. Si coincide (score ≥ 0.65), verás "AUTENTICADO ✅"

#### **Validar Liveness (sin DB):**
1. Clic en **"Validar Liveness"**
2. Solo valida que eres humano real
3. No registra ni autentica

### ⚠️ Consejos para mejor detección

- **Parpadeo:** Cierra completamente los ojos (el indicador debe mostrar "CERRADO")
- **Movimiento:** Mueve ligeramente la cabeza (izquierda/derecha o arriba/abajo)
- **Iluminación:** Buena luz frontal, evita contraluz
- **Distancia:** Mantén tu rostro centrado en el óvalo
- **Velocidad:** Parpadeo normal, no forzado ni muy rápido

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

### 1. Detección de rostro con landmarks (para visualización)
```http
POST /face/detect
Content-Type: multipart/form-data

file: imagen.jpg
```

**Respuesta:**
```json
{
  "landmarks": [
    {"x": 0.5, "y": 0.3, "z": -0.02},
    {"x": 0.52, "y": 0.31, "z": -0.021},
    ...
  ],
  "ear": 0.285,
  "total_landmarks": 468
}
```

**Uso:** Este endpoint es usado por el frontend para mostrar los 468 puntos faciales en tiempo real (cada 200ms).

### 2. Validación de Liveness (multi-frame)
```http
POST /face/validate-liveness
Content-Type: multipart/form-data

frames: [imagen1.jpg, imagen2.jpg, imagen3.jpg, imagen4.jpg, imagen5.jpg]
```

**Respuesta:**
```json
{
  "is_live": true,
  "frames_processed": 5,
  "signals": {
    "blink": true,
    "head_movement": true,
    "depth": 0.0234,
    "temporal": true,
    "temporal_checks": "5/5",
    "avg_ear": 0.27
  }
}
```

### 3. Registro biométrico
```http
POST /auth/face/register
Content-Type: multipart/form-data

user_id: "123e4567-e89b-12d3-a456-426614174000"
frames: [imagen1.jpg, imagen2.jpg, imagen3.jpg, imagen4.jpg, imagen5.jpg]
```

**Respuesta exitosa:**
```json
{
  "status": "registered",
  "user_id": "123e4567-e89b-12d3-a456-426614174000",
  "biometric_id": "789e4567-e89b-12d3-a456-426614174001",
  "liveness_signals": {
    "blink": true,
    "head_movement": true,
    "depth": 0.0234,
    "temporal": true,
    "temporal_checks": "5/5"
  }
}
```

**Error de liveness (403):**
```json
{
  "detail": {
    "message": "Liveness validation failed",
    "signals": {
      "blink": false,
      "head_movement": true,
      "depth": 0.0234,
      "temporal": true
    },
    "requirements": {
      "blink": "Debe parpadear durante la captura",
      "head_movement": "Debe mover ligeramente la cabeza",
      "depth": "Valor actual debe ser > 0.005",
      "temporal": "Debe haber variación entre frames"
    }
  }
}
```

### 4. Login biométrico
```http
POST /auth/face/login
Content-Type: multipart/form-data

frames: [imagen1.jpg, imagen2.jpg, imagen3.jpg, imagen4.jpg, imagen5.jpg]
```

**Respuesta exitosa:**
```json
{
  "authenticated": true,
  "user_id": "123e4567-e89b-12d3-a456-426614174000",
  "score": 0.87,
  "confidence": "high",
  "liveness_signals": {
    "blink": true,
    "head_movement": true,
    "depth": 0.0234,
    "temporal": true
  }
}
```

**No autenticado:**
```json
{
  "authenticated": false,
  "score": 0.52,
  "message": "Score below threshold",
  "liveness_signals": {...}
}
```

### 5. Eliminar registro biométrico
```http
DELETE /auth/face/user/{user_id}
```

**Respuesta:**
```json
{
  "message": "User biometric data deleted",
  "deleted_count": 1
}
```

## 🧠 Algoritmos

### Eye Aspect Ratio (EAR)

Fórmula para detectar parpadeo basada en las distancias entre puntos del ojo:

```
EAR = (|p2-p6| + |p3-p5|) / (2 * |p1-p4|)

Donde:
- p1, p4: Esquinas del ojo (horizontal)
- p2, p6: Puntos superiores e inferiores (vertical)
- p3, p5: Puntos intermedios (vertical)

Umbrales optimizados:
- Ojo cerrado: EAR < 0.25
- Ojo abierto: EAR > 0.28
- Rango normal: 0.25 - 0.35
```

**Landmarks usados:**
- Ojo izquierdo: [33, 160, 158, 133, 153, 144]
- Ojo derecho: [362, 385, 387, 263, 373, 380]

### Detección de Movimiento de Cabeza

```python
# Tracking de la posición de la nariz
current_pos = (nose_x, nose_y)
delta_x = abs(current_pos[0] - last_pos[0])
delta_y = abs(current_pos[1] - last_pos[1])

# Umbral: 0.0015 (muy sensible)
moved = (delta_x > 0.0015) or (delta_y > 0.0015)
```

### Profundidad 3D

```python
# Diferencia en eje Z entre nariz y promedio de ojos
nose_z = landmarks[1]["z"]
eyes_z = (landmarks[33]["z"] + landmarks[263]["z"]) / 2
depth = abs(nose_z - eyes_z)

# Umbral: 0.005 (flexible)
depth_ok = depth > 0.005
```

### Coherencia Temporal

```python
# Variación entre frames consecutivos
variation = sum(
    abs(current[i] - previous[i]) 
    for i in range(len(current))
)

# Umbral: 0.01
temporal_ok = variation > 0.01

# Validación final: al menos 50% de checks deben pasar
valid = sum(checks) >= len(checks) * 0.5
```

### Similitud de Coseno (Face Matching)

```python
similarity = dot(embedding_a, embedding_b) / (norm(a) * norm(b))

Niveles de confianza:
- ≥ 0.75: Alta confianza (misma persona)
- 0.65 - 0.75: Media confianza (match)
- < 0.65: Baja confianza (persona diferente)

Threshold por defecto: 0.65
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
│   ├── main.py                          # FastAPI app + CORS + routers
│   ├── core/
│   │   ├── config.py                    # Settings (DATABASE_URL, thresholds)
│   │   └── logger.py                    # Logging configuration
│   ├── database/
│   │   ├── models.py                    # FaceBiometric model
│   │   └── connection.py                # PostgreSQL engine + sessions
│   ├── models/
│   │   ├── face_landmarker.task         # MediaPipe model (468 landmarks)
│   │   └── response_models.py           # Pydantic schemas
│   ├── routes/
│   │   ├── face_routes.py               # /face/detect, /face/validate-liveness
│   │   └── auth_routes.py               # /auth/face/register, /auth/face/login
│   ├── services/
│   │   ├── face_mesh_service.py         # MediaPipe Face Mesh wrapper
│   │   ├── liveness_service.py          # EAR + BlinkDetector
│   │   ├── head_movement_service.py     # HeadMovementDetector
│   │   ├── depth_service.py             # depth_variation (Z-axis)
│   │   ├── temporal_service.py          # temporal_variation
│   │   ├── face_embedding_service.py    # InsightFace ArcFace (512D)
│   │   └── scoring_service.py           # Cosine similarity
│   └── utils/
│       ├── image_utils.py               # OpenCV preprocessing
│       ├── landmarks_utils.py           # Landmark calculations
│       └── time_utils.py                # Performance timing
├── index.html                           # Frontend con visualización de landmarks
├── setup_db.py                          # Script de inicialización de DB
├── check_db.py                          # Script de verificación de DB
├── test_biometric.py                    # Script de testing con cámara
├── requirements.txt                     # Dependencias Python
├── .env                                 # Variables de entorno (DATABASE_URL)
├── .gitignore                           # Git ignore (Python, .env, __pycache__)
├── Dockerfile                           # Containerización
└── README.md                            # Documentación
```

## 🎨 Frontend Features

El archivo `index.html` incluye:

- **Canvas overlay** con visualización de 468 landmarks en tiempo real
- **Tracking continuo** cada 200ms usando `/face/detect`
- **Indicador EAR** con estados visuales:
  - 🟢 Verde: Ojo abierto (> 0.28)
  - 🔴 Rojo: Ojo cerrado (< 0.25)
  - 🟡 Amarillo: Estado intermedio
- **3 modos de operación:**
  1. Registro de usuario (genera UUID automático)
  2. Login facial (compara con DB)
  3. Validación de liveness (sin DB)
- **Captura de 5 frames** con intervalo de 500ms (total 2.5 segundos)
- **Manejo de errores** detallado con señales de liveness fallidas

## 🔒 Seguridad

- ✅ **No se almacenan fotos**, solo embeddings de 512 dimensiones
- ✅ **Liveness obligatorio** para registro y login (anti-spoofing)
- ✅ **Validación multi-señal** con 4 indicadores independientes
- ✅ **Threshold configurable** para autenticación (default: 0.65)
- ✅ **CORS configurado** para desarrollo local
- ✅ **Validación de entrada** con Pydantic
- ✅ **Logging detallado** para debugging y auditoría
- ✅ **PostgreSQL** con índices optimizados
- ✅ **UUID v4** para identificadores únicos

## 🐛 Debugging

### Ver logs del servidor

El servidor muestra logs detallados de cada validación de liveness:

```
INFO: Liveness validation: blink=True, head=True, depth=0.0234 (ok=True), temporal=5/5 (ok=True), is_live=True
```

### Verificar base de datos

```bash
python check_db.py
```

Muestra:
- Estructura de la tabla
- Cantidad de registros
- Dimensiones de embeddings
- Registros recientes

### Testing con cámara

```bash
python test_biometric.py
```

Menú interactivo:
1. Registrar usuario con cámara
2. Login con cámara
3. Ver usuarios registrados
4. Salir

### Errores comunes

**403 Forbidden - Liveness failed:**
- Verifica que estés parpadeando completamente
- Mueve la cabeza durante la captura
- Revisa el indicador EAR en pantalla (debe pasar de ABIERTO → CERRADO → ABIERTO)

**No se detectó rostro:**
- Verifica buena iluminación
- Centra tu rostro en el óvalo
- Mantén una distancia adecuada de la cámara

**Error de conexión a PostgreSQL:**
- Verifica que PostgreSQL esté corriendo
- Revisa la URL en `.env`
- Ejecuta `python setup_db.py` para crear la tabla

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