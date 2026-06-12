# 🔐 Face Liveness & Biometric Authentication API

Sistema completo de detección de liveness facial y autenticación biométrica usando MediaPipe + InsightFace con visualización en tiempo real de 468 landmarks. Diseñado como el motor biométrico del ecosistema de Carnicería San Agustín.

---

## ✨ Características Principales

*   **Detección de Rostro con landmarks**: 468 landmarks usando MediaPipe Face Mesh.
*   **Liveness Detection multi-señal optimizada**:
    *   👁️ **Parpadeo (EAR)**: Detección de parpadeo (Eye Aspect Ratio) con umbrales flexibles.
    *   🔄 **Movimiento de Cabeza**: Micro-movimientos sensibles de la nariz.
    *   📏 **Profundidad 3D (Eje Z)**: Variación de distancia entre nariz y ojos.
    *   ⏱️ **Coherencia Temporal**: Variación controlada entre frames consecutivos.
*   **Registro Biométrico Seguro**: Genera embeddings de 512 dimensiones usando InsightFace ArcFace. **No se almacenan fotos físicas**, garantizando la privacidad del usuario.
*   **Autenticación Facial por Similitud de Coseno** directa contra base de datos PostgreSQL.

---

## 🏗️ Arquitectura del Sistema

```
      [ Frontend / Cámara Web / Canvas ]
                       │ (Envío de frames procesados)
                       ▼
             [ API FastAPI (Python) ]
                       │
       ┌───────────────┼───────────────┐
       ▼               ▼               ▼
 [ MediaPipe ]  [ InsightFace ]  [ PostgreSQL ]
  Landmarks      512D Embeddings  Comparación Cosine
```

---

## ⚙️ Parámetros de Configuración & Umbrales

*   **EAR (Eye Aspect Ratio)**:
    *   *Ojo cerrado*: EAR < 0.25
    *   *Ojo abierto*: EAR > 0.28
*   **Movimiento de cabeza**: Umbral de delta de nariz > 0.0015
*   **Profundidad 3D**: Delta de profundidad > 0.005
*   **Coherencia Temporal**: Requiere al menos un 50% de frames consecutivos válidos.

---

## 🚀 Instalación y Puesta en Marcha

### 1. Requisitos
*   Python v3.9 o superior
*   Base de datos PostgreSQL

### 2. Configurar Entorno Virtual
```bash
# Crear entorno
python -m venv .venv

# Activar entorno (Windows)
.venv\Scripts\activate

# Activar entorno (Linux/macOS)
source .venv/bin/activate
```

### 3. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 4. Configurar Variables de Entorno (`.env`)
```env
DATABASE_URL="postgresql://postgres:postgres@localhost:5432/face_auth"
```

### 5. Iniciar la base de datos y el servidor
```bash
# Configurar base de datos
python setup_db.py

# Iniciar servidor Uvicorn
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

---

## 📡 Endpoints de la API

*   `POST /face/detect` - Retorna los landmarks y el EAR de un solo frame.
*   `POST /face/validate-liveness` - Valida si el usuario es un humano real a partir de múltiples frames.
*   `POST /auth/face/register` - Registra un usuario asociando su `user_id` a su firma biométrica.
*   `POST /auth/face/login` - Autentica a un usuario y valida su liveness.
*   `DELETE /auth/face/user/{user_id}` - Elimina el registro biométrico de un usuario.

> 📚 **Documentación Interactiva (Swagger)**: Disponible en `http://localhost:8000/docs`