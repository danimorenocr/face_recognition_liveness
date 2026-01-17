import cv2
import numpy as np


class FaceEmbeddingService:
    """
    Servicio para generar embeddings faciales usando InsightFace.
    Genera vectores de 512 dimensiones para identificación facial.
    """
    
    def __init__(self):
        try:
            from insightface.app import FaceAnalysis
            
            self.app = FaceAnalysis(
                name="buffalo_l",
                providers=["CPUExecutionProvider"]
            )
            self.app.prepare(ctx_id=0, det_size=(640, 640))
            self.initialized = True
        except Exception as e:
            print(f"⚠️  InsightFace no disponible: {e}")
            print("   Para instalarlo: pip install insightface onnxruntime")
            self.initialized = False

    def get_embedding(self, image_bgr):
        """
        Extrae el embedding facial de una imagen.
        
        Args:
            image_bgr: Imagen en formato BGR (OpenCV)
            
        Returns:
            list: Vector de 512 dimensiones o None si no hay rostro
        """
        if not self.initialized:
            raise RuntimeError("InsightFace no está inicializado")
        
        faces = self.app.get(image_bgr)

        if not faces:
            return None

        # Retornar el embedding del primer rostro detectado
        return faces[0].embedding.tolist()

    def cosine_similarity(self, embedding_a, embedding_b):
        """
        Calcula la similitud de coseno entre dos embeddings.
        
        Args:
            embedding_a: Primer embedding
            embedding_b: Segundo embedding
            
        Returns:
            float: Similitud entre 0 y 1 (1 = idénticos)
        """
        a = np.array(embedding_a)
        b = np.array(embedding_b)
        
        return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))
