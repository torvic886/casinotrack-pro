"""
===============================================
CASINOTRACK PRO - MODELO: USUARIO
Modelo SQLAlchemy para tabla usuarios
===============================================
"""

from sqlalchemy import Column, Integer, String, Boolean, DateTime, CheckConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime

from app.database import Base


class Usuario(Base):
    """
    Modelo de Usuario del sistema.
    
    Roles:
        - admin: Control total del sistema
        - usuario: Acceso limitado (registro de recaudos, consultas básicas)
    """
    
    __tablename__ = "usuarios"
    
    # ===============================================
    # COLUMNAS
    # ===============================================
    
    id = Column(
        Integer,
        primary_key=True,
        index=True,
        comment="ID único del usuario"
    )
    
    username = Column(
        String(50),
        unique=True,
        nullable=False,
        index=True,
        comment="Nombre de usuario (login)"
    )
    
    password_hash = Column(
        String(255),
        nullable=False,
        comment="Password hasheado con bcrypt"
    )
    
    rol = Column(
        String(20),
        nullable=False,
        index=True,
        comment="Rol del usuario: admin o usuario"
    )
    
    nombre_completo = Column(
        String(100),
        nullable=True,
        comment="Nombre completo del usuario"
    )
    
    email = Column(
        String(100),
        nullable=True,
        index=True,
        comment="Email del usuario"
    )
    
    activo = Column(
        Boolean,
        default=True,
        nullable=False,
        index=True,
        comment="Usuario activo (true) o desactivado (false)"
    )
    
    fecha_creacion = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        comment="Fecha de creación del usuario"
    )
    
    # ===============================================
    # CONSTRAINTS
    # ===============================================
    
    __table_args__ = (
        CheckConstraint(
            "rol IN ('admin', 'usuario')",
            name="chk_usuario_rol"
        ),
        CheckConstraint(
            "LENGTH(username) >= 3",
            name="chk_username_length"
        ),
    )
    
    # ===============================================
    # RELATIONSHIPS
    # ===============================================
    
    # Recaudos registrados por este usuario
    recaudos = relationship(
        "Recaudo",
        back_populates="usuario",
        foreign_keys="Recaudo.usuario_id"
    )
    
    # Reportes generados por este usuario
    reportes = relationship(
        "ReporteGuardado",
        back_populates="usuario",
        foreign_keys="ReporteGuardado.usuario_id"
    )
    
    # Configuraciones modificadas por este usuario
    configuraciones_modificadas = relationship(
        "Configuracion",
        back_populates="usuario_modificacion",
        foreign_keys="Configuracion.usuario_modificacion_id"
    )
    
    # Auditoría de acciones del usuario
    acciones_auditoria = relationship(
        "Auditoria",
        back_populates="usuario",
        foreign_keys="Auditoria.usuario_id"
    )
    
    # ===============================================
    # MÉTODOS
    # ===============================================
    
    def __repr__(self) -> str:
        return f"<Usuario(id={self.id}, username='{self.username}', rol='{self.rol}')>"
    
    def to_dict(self) -> dict:
        """Convertir usuario a diccionario (sin password_hash)"""
        return {
            "id": self.id,
            "username": self.username,
            "rol": self.rol,
            "nombre_completo": self.nombre_completo,
            "email": self.email,
            "activo": self.activo,
            "fecha_creacion": self.fecha_creacion.isoformat() if self.fecha_creacion else None
        }
    
    def es_admin(self) -> bool:
        """Verificar si el usuario es administrador"""
        return self.rol == "admin"
    
    def es_usuario(self) -> bool:
        """Verificar si el usuario es usuario normal"""
        return self.rol == "usuario"
    
    def puede_modificar_configuraciones(self) -> bool:
        """Verificar si puede modificar configuraciones (solo admin)"""
        return self.es_admin()
    
    def puede_gestionar_usuarios(self) -> bool:
        """Verificar si puede gestionar usuarios (solo admin)"""
        return self.es_admin()
    
    def puede_ver_auditoria(self) -> bool:
        """Verificar si puede ver auditoría completa (solo admin)"""
        return self.es_admin()
    
    @property
    def esta_activo(self) -> bool:
        """Propiedad para verificar si el usuario está activo"""
        return self.activo is True