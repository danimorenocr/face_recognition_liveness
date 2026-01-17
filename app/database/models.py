import uuid
from sqlalchemy import Column, String, ARRAY, Float, Boolean, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from app.database.connection import Base


class FaceBiometric(Base):
    """
    Modelo para almacenar embeddings faciales.
    NO guarda fotos, solo vectores de 512 dimensiones.
    """
    __tablename__ = "face_biometrics"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    embedding = Column(ARRAY(Float), nullable=False)  # 512 dimensiones
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    active = Column(Boolean, default=True, index=True)

    def __repr__(self):
        return f"<FaceBiometric(id={self.id}, user_id={self.user_id})>"
