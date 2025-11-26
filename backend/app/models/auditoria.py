"""
===============================================
CASINOTRACK PRO - MODELO: AUDITORÍA
Modelo SQLAlchemy para tabla auditoria
===============================================
"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime

from app.database import Base


class Auditoria(Base):
    """
    Modelo de Auditoría.
    
    Registra todas las acciones críticas del sistema:
        - Login/logout
        - Creación/modificación/eliminación de registros
        - Cambios en configuraciones
        - Generación de reportes
        - Reinicio de contadores
    """
    
    __tablename__ = "auditoria"
    
    # ===============================================
    # COLUMNAS
    # ===============================================
    
    id = Column(
        Integer,
        primary_key=True,
        index=True,
        comment="ID único del registro de auditoría"
    )
    
    usuario_id = Column(
        Integer,
        ForeignKey("usuarios.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
        comment="Usuario que realizó la acción"
    )
    
    accion = Column(
        String(100),
        nullable=False,
        index=True,
        comment="Acción realizada (ej: crear_maquina, registrar_recaudo, etc.)"
    )
    
    tabla_afectada = Column(
        String(50),
        nullable=True,
        index=True,
        comment="Tabla de la base de datos afectada"
    )
    
    registro_afectado_id = Column(
        Integer,
        nullable=True,
        comment="ID del registro afectado"
    )
    
    datos_anteriores = Column(
        JSONB,
        nullable=True,
        comment="JSON con datos antes del cambio"
    )
    
    datos_nuevos = Column(
        JSONB,
        nullable=True,
        comment="JSON con datos después del cambio"
    )
    
    ip_address = Column(
        String(50),
        nullable=True,
        comment="Dirección IP del usuario"
    )
    
    user_agent = Column(
        String(255),
        nullable=True,
        comment="User agent del navegador"
    )
    
    timestamp = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        index=True,
        comment="Fecha y hora de la acción"
    )
    
    # ===============================================
    # RELATIONSHIPS
    # ===============================================
    
    # Usuario que realizó la acción
    usuario = relationship(
        "Usuario",
        back_populates="acciones_auditoria",
        foreign_keys=[usuario_id]
    )
    
    # ===============================================
    # MÉTODOS
    # ===============================================
    
    def __repr__(self) -> str:
        return f"<Auditoria(id={self.id}, accion='{self.accion}', usuario_id={self.usuario_id}, timestamp={self.timestamp})>"
    
    def to_dict(self) -> dict:
        """Convertir auditoría a diccionario"""
        return {
            "id": self.id,
            "usuario_id": self.usuario_id,
            "usuario_username": self.usuario.username if self.usuario else "Sistema",
            "usuario_nombre": self.usuario.nombre_completo if self.usuario else "Sistema",
            "accion": self.accion,
            "tabla_afectada": self.tabla_afectada,
            "registro_afectado_id": self.registro_afectado_id,
            "datos_anteriores": self.datos_anteriores,
            "datos_nuevos": self.datos_nuevos,
            "ip_address": self.ip_address,
            "user_agent": self.user_agent,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None
        }
    
    def to_dict_simple(self) -> dict:
        """Convertir a diccionario simplificado (sin datos completos)"""
        return {
            "id": self.id,
            "usuario_username": self.usuario.username if self.usuario else "Sistema",
            "accion": self.accion,
            "tabla_afectada": self.tabla_afectada,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None
        }
    
    @property
    def accion_legible(self) -> str:
        """Obtener descripción legible de la acción"""
        acciones = {
            "login": "Inicio de sesión",
            "logout": "Cierre de sesión",
            "crear_maquina": "Crear máquina",
            "editar_maquina": "Editar máquina",
            "eliminar_maquina": "Eliminar máquina",
            "registrar_recaudo": "Registrar recaudo",
            "generar_reporte": "Generar reporte",
            "modificar_configuracion": "Modificar configuración",
            "reinicio_contadores": "Reinicio de contadores",
            "crear_usuario": "Crear usuario",
            "editar_usuario": "Editar usuario",
            "eliminar_usuario": "Eliminar usuario",
            "cambiar_password": "Cambiar contraseña",
            "inicializacion_sistema": "Inicialización del sistema"
        }
        return acciones.get(self.accion, self.accion)
    
    @staticmethod
    def crear_log(
        accion: str,
        usuario_id: int = None,
        tabla_afectada: str = None,
        registro_afectado_id: int = None,
        datos_anteriores: dict = None,
        datos_nuevos: dict = None,
        ip_address: str = None,
        user_agent: str = None
    ) -> dict:
        """
        Crear diccionario para nuevo log de auditoría.
        
        Args:
            accion: Acción realizada
            usuario_id: ID del usuario
            tabla_afectada: Tabla afectada
            registro_afectado_id: ID del registro
            datos_anteriores: Datos antes del cambio
            datos_nuevos: Datos después del cambio
            ip_address: IP del usuario
            user_agent: User agent
        
        Returns:
            Diccionario con datos del log
        """
        return {
            "accion": accion,
            "usuario_id": usuario_id,
            "tabla_afectada": tabla_afectada,
            "registro_afectado_id": registro_afectado_id,
            "datos_anteriores": datos_anteriores,
            "datos_nuevos": datos_nuevos,
            "ip_address": ip_address,
            "user_agent": user_agent
        }
    
    @staticmethod
    def acciones_criticas() -> list:
        """
        Obtener lista de acciones críticas que siempre deben auditarse.
        
        Returns:
            Lista de acciones críticas
        """
        return [
            "login",
            "logout",
            "crear_usuario",
            "editar_usuario",
            "eliminar_usuario",
            "cambiar_password",
            "modificar_configuracion",
            "reinicio_contadores",
            "generar_reporte"
        ]