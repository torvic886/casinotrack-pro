"""
===============================================
CASINOTRACK PRO - MODELO: CONFIGURACIÓN
Modelo SQLAlchemy para tabla configuraciones
===============================================
"""

from sqlalchemy import Column, Integer, Float, String, Text, DateTime, ForeignKey, CheckConstraint, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime

from app.database import Base


class Configuracion(Base):
    """
    Modelo de Configuración del Sistema.
    
    Almacena configuraciones versionadas por año:
        - GastoEnergia: Descuento por máquina (Tabla 1)
        - GastoTransporte: Descuento total (Tabla 1)
        - Otras configuraciones del sistema
    
    Cada configuración puede tener diferentes valores por año.
    """
    
    __tablename__ = "configuraciones"
    
    # ===============================================
    # COLUMNAS
    # ===============================================
    
    id = Column(
        Integer,
        primary_key=True,
        index=True,
        comment="ID único de la configuración"
    )
    
    nombre = Column(
        String(100),
        nullable=False,
        index=True,
        comment="Nombre de la configuración (ej: GastoEnergia, GastoTransporte)"
    )
    
    valor = Column(
        Float,
        nullable=False,
        comment="Valor de la configuración"
    )
    
    descripcion = Column(
        Text,
        nullable=True,
        comment="Descripción detallada de la configuración"
    )
    
    tipo = Column(
        String(50),
        nullable=True,
        index=True,
        comment="Tipo de configuración: descuento, general, sistema"
    )
    
    anio_vigencia = Column(
        Integer,
        nullable=False,
        index=True,
        comment="Año en que aplica esta configuración"
    )
    
    fecha_modificacion = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
        comment="Fecha de última modificación"
    )
    
    usuario_modificacion_id = Column(
        Integer,
        ForeignKey("usuarios.id", ondelete="SET NULL"),
        nullable=True,
        comment="Usuario que realizó la última modificación"
    )
    
    # ===============================================
    # CONSTRAINTS
    # ===============================================
    
    __table_args__ = (
        UniqueConstraint(
            "nombre",
            "anio_vigencia",
            name="unique_config_anio"
        ),
        CheckConstraint(
            "valor >= 0",
            name="chk_valor_positivo"
        ),
        CheckConstraint(
            "anio_vigencia >= 2020 AND anio_vigencia <= 2100",
            name="chk_anio_valido"
        ),
    )
    
    # ===============================================
    # RELATIONSHIPS
    # ===============================================
    
    # Usuario que modificó la configuración
    usuario_modificacion = relationship(
        "Usuario",
        back_populates="configuraciones_modificadas",
        foreign_keys=[usuario_modificacion_id]
    )
    
    # ===============================================
    # MÉTODOS
    # ===============================================
    
    def __repr__(self) -> str:
        return f"<Configuracion(id={self.id}, nombre='{self.nombre}', valor={self.valor}, año={self.anio_vigencia})>"
    
    def to_dict(self) -> dict:
        """Convertir configuración a diccionario"""
        return {
            "id": self.id,
            "nombre": self.nombre,
            "valor": round(self.valor, 2),
            "descripcion": self.descripcion,
            "tipo": self.tipo,
            "anio_vigencia": self.anio_vigencia,
            "fecha_modificacion": self.fecha_modificacion.isoformat() if self.fecha_modificacion else None,
            "usuario_modificacion_id": self.usuario_modificacion_id,
            "usuario_modificacion_nombre": self.usuario_modificacion.nombre_completo if self.usuario_modificacion else None
        }
    
    @property
    def es_descuento(self) -> bool:
        """Verificar si la configuración es un descuento"""
        return self.tipo == "descuento"
    
    @property
    def es_gasto_energia(self) -> bool:
        """Verificar si es la configuración de GastoEnergia"""
        return self.nombre == "GastoEnergia"
    
    @property
    def es_gasto_transporte(self) -> bool:
        """Verificar si es la configuración de GastoTransporte"""
        return self.nombre == "GastoTransporte"
    
    @staticmethod
    def crear_configuracion_defecto(
        nombre: str,
        valor: float,
        descripcion: str,
        tipo: str,
        anio: int
    ) -> dict:
        """
        Crear diccionario con configuración por defecto.
        
        Args:
            nombre: Nombre de la configuración
            valor: Valor
            descripcion: Descripción
            tipo: Tipo de configuración
            anio: Año de vigencia
        
        Returns:
            Diccionario con los datos
        """
        return {
            "nombre": nombre,
            "valor": valor,
            "descripcion": descripcion,
            "tipo": tipo,
            "anio_vigencia": anio
        }
    
    @staticmethod
    def configuraciones_por_defecto(anio: int) -> list:
        """
        Obtener lista de configuraciones por defecto para un año.
        
        Args:
            anio: Año de vigencia
        
        Returns:
            Lista de configuraciones por defecto
        """
        return [
            {
                "nombre": "GastoEnergia",
                "valor": 40000.00,
                "descripcion": "Gasto de energía eléctrica por máquina. Se descuenta a cada máquina de la Tabla 1.",
                "tipo": "descuento",
                "anio_vigencia": anio
            },
            {
                "nombre": "GastoTransporte",
                "valor": 30000.00,
                "descripcion": "Gasto de transporte para recaudo. Se descuenta una sola vez del total de Tabla 1.",
                "tipo": "descuento",
                "anio_vigencia": anio
            },
            {
                "nombre": "UmbralBajoRendimiento",
                "valor": 0.30,
                "descripcion": "Umbral para alertar bajo rendimiento (0.30 = 30% debajo del promedio)",
                "tipo": "sistema",
                "anio_vigencia": anio
            }
        ]