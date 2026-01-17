"""
Script para probar el registro y login biométrico usando la API.
Captura frames de la cámara y los envía al backend.
"""
import cv2
import requests
import time
import uuid

API_BASE = "http://localhost:8000"

def capture_frames_from_camera(num_frames=5, interval=0.5):
    """Captura frames de la cámara web"""
    print(f"📷 Abriendo cámara...")
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("❌ No se pudo abrir la cámara")
        return None
    
    print(f"✅ Cámara abierta")
    print(f"📸 Capturando {num_frames} frames...")
    print(f"   ⏱️  Parpadea y mueve ligeramente la cabeza durante {num_frames * interval:.1f} segundos")
    
    frames = []
    frame_count = 0
    
    # Esperar a que la cámara se estabilice
    for _ in range(10):
        cap.read()
    
    while frame_count < num_frames:
        ret, frame = cap.read()
        
        if not ret:
            print("❌ Error al capturar frame")
            break
        
        # Codificar frame como JPEG
        _, buffer = cv2.imencode('.jpg', frame)
        frames.append(buffer.tobytes())
        
        frame_count += 1
        print(f"   ✓ Frame {frame_count}/{num_frames} capturado")
        
        # Esperar intervalo entre frames
        time.sleep(interval)
    
    cap.release()
    
    print(f"✅ {len(frames)} frames capturados exitosamente")
    return frames


def register_user(user_id, frames):
    """Registra un usuario con sus frames faciales"""
    print(f"\n📝 Registrando usuario {user_id}...")
    
    files = [('frames', (f'frame{i}.jpg', frame, 'image/jpeg')) 
             for i, frame in enumerate(frames)]
    
    data = {'user_id': user_id}
    
    try:
        response = requests.post(
            f"{API_BASE}/auth/face/register",
            files=files,
            data=data,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Usuario registrado exitosamente")
            print(f"   User ID: {result['user_id']}")
            print(f"   Biometric ID: {result['biometric_id']}")
            print(f"   Liveness: {result['liveness_signals']}")
            return True
        else:
            print(f"❌ Error al registrar: {response.status_code}")
            print(f"   {response.json()}")
            return False
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False


def login_user(frames):
    """Intenta hacer login con los frames capturados"""
    print(f"\n🔐 Intentando login...")
    
    files = [('frames', (f'frame{i}.jpg', frame, 'image/jpeg')) 
             for i, frame in enumerate(frames)]
    
    try:
        response = requests.post(
            f"{API_BASE}/auth/face/login",
            files=files,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            if result['authenticated']:
                print(f"✅ Login exitoso")
                print(f"   User ID: {result['user_id']}")
                print(f"   Score: {result['score']}")
                print(f"   Confidence: {result['confidence']}")
            else:
                print(f"❌ Login fallido - No se reconoció el rostro")
                print(f"   Score: {result.get('score', 'N/A')}")
            return result['authenticated']
        else:
            print(f"❌ Error al hacer login: {response.status_code}")
            print(f"   {response.json()}")
            return False
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False


def main():
    print("=" * 80)
    print("🧪 PRUEBA DE REGISTRO Y LOGIN BIOMÉTRICO")
    print("=" * 80)
    
    print("\n¿Qué deseas hacer?")
    print("1. Registrar nuevo usuario")
    print("2. Hacer login")
    print("3. Ambos (registro + login)")
    
    choice = input("\nOpción (1/2/3): ").strip()
    
    if choice not in ['1', '2', '3']:
        print("❌ Opción inválida")
        return
    
    if choice in ['1', '3']:
        # Registrar
        print("\n" + "=" * 80)
        print("📝 REGISTRO DE USUARIO")
        print("=" * 80)
        user_id = str(uuid.uuid4())
        print(f"   Generando User ID: {user_id}")
        input("\nPresiona ENTER para iniciar captura...")
        
        frames = capture_frames_from_camera(num_frames=5, interval=0.5)
        if frames:
            register_user(user_id, frames)
    
    if choice in ['2', '3']:
        # Login
        print("\n" + "=" * 80)
        print("🔐 LOGIN")
        print("=" * 80)
        input("\nPresiona ENTER para iniciar captura...")
        
        frames = capture_frames_from_camera(num_frames=5, interval=0.5)
        if frames:
            login_user(frames)
    
    print("\n" + "=" * 80)
    print("✅ Prueba completada")
    print("=" * 80)
    print("\n💡 Para ver los datos guardados, ejecuta: python check_db.py")


if __name__ == "__main__":
    main()
