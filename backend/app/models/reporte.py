"""
===============================================
CASINOTRACK PRO - MODELO: REPORTE GUARDADO
Modelo SQLAlchemy para tabla reportes_guardados
===============================================
"""

from sqlalchemy import Column, Integer, Float, DateTime, Date, SmallInteger, ForeignKey, Text, CheckConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime, date
import json

from app.database import Base


class ReporteGuardado(Base):
    """
    Modelo de Reporte Guardado.
    
    Almacena reportes generados con:
        - Tabla 1: Máquinas principales (con descuentos)
        - Tabla 2: 2 máquinas seleccionadas (sin descuentos)
        - Total General: Subtotal_Tabla1 + Total_Tabla2
    """
    
    __tablename__ = "reportes_guardados"
    
    # ===============================================
    # COLUMNAS
    # ===============================================
    
    id = Column(
        Integer,
        primary_key=True,
        index=True,
        comment="ID único del reporte"
    )
    
    fecha_reporte = Column(
        Date,
        nullable=False,
        index=True,
        comment="Fecha del recaudo reportado"
    )
    
    numero_recaudo = Column(
        SmallInteger,
        nullable=False,
        index=True,
        comment="Número de recaudo (1, 2 o 3)"
    )
    
    fecha_generacion = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        index=True,
        comment="Fecha y hora de generación del reporte"
    )
    
    # ===============================================
    # DATOS DE TABLA 1
    # ===============================================
    
    maquinas_tabla1 = Column(
        JSONB,
        nullable=False,
        comment="JSON con array de máquinas de Tabla 1: [{id, nombre, utilidad_f}]"
    )
    
    subtotal_tabla1 = Column(
        Float,
        nullable=False,
        comment="Suma de Utilidad_F de todas las máquinas de Tabla 1"
    )
    
    gasto_transporte_aplicado = Column(
        Float,
        nullable=True,
        comment="Valor de GastoTransporte descontado (solo visual en Tabla 1)"
    )
    
    total_tabla1 = Column(
        Float,
        nullable=False,
        comment="Subtotal_Tabla1 - GastoTransporte (solo visual)"
    )
    
    # ===============================================
    # DATOS DE TABLA 2
    # ===============================================
    
    maquinas_tabla2 = Column(
        JSONB,
        nullable=False,
        comment="JSON con array de 2 máquinas de Tabla 2: [{id, nombre, utilidad_f}]"
    )
    
    total_tabla2 = Column(
        Float,
        nullable=False,
        comment="Suma de Utilidad_F de las 2 máquinas (sin descuentos)"
    )
    
    # ===============================================
    # TOTAL GENERAL
    # ===============================================
    
    total_general = Column(
        Float,
        nullable=False,
        comment="Subtotal_Tabla1 + Total_Tabla2 (GastoTransporte NO afecta)"
    )
    
    # ===============================================
    # CONFIGURACIONES USADAS
    # ===============================================
    
    gasto_energia_vigente = Column(
        Float,
        nullable=False,
        comment="Valor de GastoEnergia usado en este reporte"
    )
    
    gasto_transporte_vigente = Column(
        Float,
        nullable=False,
        comment="Valor de GastoTransporte usado en este reporte"
    )
    
    # ===============================================
    # JSON COMPLETO
    # ===============================================
    
    datos_completos = Column(
        JSONB,
        nullable=False,
        comment="JSON con todo el reporte completo"
    )
    
    # ===============================================
    # METADATOS
    # ===============================================
    
    usuario_id = Column(
        Integer,
        ForeignKey("usuarios.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
        comment="Usuario que generó el reporte"
    )
    
    # ===============================================
    # CONSTRAINTS
    # ===============================================
    
    __table_args__ = (
        CheckConstraint(
            "numero_recaudo IN (1, 2, 3)",
            name="chk_numero_recaudo"
        ),
        CheckConstraint(
            "subtotal_tabla1 >= 0 AND total_tabla1 >= 0 AND total_tabla2 >= 0 AND total_general >= 0",
            name="chk_totales_positivos"
        ),
    )
    
    # ===============================================
    # RELATIONSHIPS
    # ===============================================
    
    # Usuario que generó el reporte
    usuario = relationship(
        "Usuario",
        back_populates="reportes",
        foreign_keys=[usuario_id]
    )
    
    # ===============================================
    # MÉTODOS
    # ===============================================
    
    def __repr__(self) -> str:
        return f"<ReporteGuardado(id={self.id}, fecha={self.fecha_reporte}, recaudo={self.numero_recaudo})>"
    
    def to_dict(self) -> dict:
        """Convertir reporte a diccionario"""
        return {
            "id": self.id,
            "fecha_reporte": self.fecha_reporte.isoformat() if self.fecha_reporte else None,
            "numero_recaudo": self.numero_recaudo,
            "fecha_generacion": self.fecha_generacion.isoformat() if self.fecha_generacion else None,
            "maquinas_tabla1": self.maquinas_tabla1,
            "subtotal_tabla1": round(self.subtotal_tabla1, 2),
            "gasto_transporte_aplicado": round(self.gasto_transporte_aplicado, 2) if self.gasto_transporte_aplicado else 0.0,
            "total_tabla1": round(self.total_tabla1, 2),
            "maquinas_tabla2": self.maquinas_tabla2,
            "total_tabla2": round(self.total_tabla2, 2),
            "total_general": round(self.total_general, 2),
            "gasto_energia_vigente": round(self.gasto_energia_vigente, 2),
            "gasto_transporte_vigente": round(self.gasto_transporte_vigente, 2),
            "usuario_id": self.usuario_id,
            "usuario_nombre": self.usuario.nombre_completo if self.usuario else None
        }
    
    def to_dict_completo(self) -> dict:
        """Convertir a diccionario completo con toda la información"""
        import json
        
        # Parsear datos_completos si es string
        if isinstance(self.datos_completos, str):
            datos = json.loads(self.datos_completos)
        else:
            datos = self.datos_completos
        
        # AGREGAR las cantidades si no existen
        if 'cantidad_maquinas_tabla1' not in datos:
            datos['cantidad_maquinas_tabla1'] = len(self.maquinas_tabla1) if isinstance(self.maquinas_tabla1, list) else len(json.loads(self.maquinas_tabla1))
        
        if 'cantidad_maquinas_tabla2' not in datos:
            datos['cantidad_maquinas_tabla2'] = len(self.maquinas_tabla2) if isinstance(self.maquinas_tabla2, list) else len(json.loads(self.maquinas_tabla2))
        
        return datos
    
    @property
    def cantidad_maquinas_tabla1(self) -> int:
        """Obtener cantidad de máquinas en Tabla 1"""
        if isinstance(self.maquinas_tabla1, list):
            return len(self.maquinas_tabla1)
        return 0
    
    @property
    def cantidad_maquinas_tabla2(self) -> int:
        """Obtener cantidad de máquinas en Tabla 2"""
        if isinstance(self.maquinas_tabla2, list):
            return len(self.maquinas_tabla2)
        return 0
    
    @property
    def total_maquinas(self) -> int:
        """Obtener total de máquinas en el reporte"""
        return self.cantidad_maquinas_tabla1 + self.cantidad_maquinas_tabla2
    
    def obtener_maquina_tabla1(self, maquina_id: int) -> dict:
        """
        Obtener datos de una máquina específica de Tabla 1.
        
        Args:
            maquina_id: ID de la máquina
        
        Returns:
            Diccionario con datos de la máquina o None
        """
        if isinstance(self.maquinas_tabla1, list):
            for maquina in self.maquinas_tabla1:
                if maquina.get("id") == maquina_id:
                    return maquina
        return None
    
    def obtener_maquina_tabla2(self, maquina_id: int) -> dict:
        """
        Obtener datos de una máquina específica de Tabla 2.
        
        Args:
            maquina_id: ID de la máquina
        
        Returns:
            Diccionario con datos de la máquina o None
        """
        if isinstance(self.maquinas_tabla2, list):
            for maquina in self.maquinas_tabla2:
                if maquina.get("id") == maquina_id:
                    return maquina
        return None
    
    @staticmethod
    def calcular_totales(
        maquinas_tabla1: list,
        maquinas_tabla2: list,
        gasto_transporte: float
    ) -> dict:
        """
        Calcular totales del reporte.
        
        Args:
            maquinas_tabla1: Lista de máquinas de Tabla 1
            maquinas_tabla2: Lista de máquinas de Tabla 2
            gasto_transporte: Valor de GastoTransporte
        
        Returns:
            Diccionario con todos los totales
        """
        # Subtotal Tabla 1: Suma de todas las Utilidad_F
        subtotal_tabla1 = sum(m.get("utilidad_f", 0) for m in maquinas_tabla1)
        
        # Total Tabla 1: Subtotal - GastoTransporte (solo visual)
        total_tabla1 = subtotal_tabla1 - gasto_transporte
        
        # Total Tabla 2: Suma de las 2 Utilidad_F
        total_tabla2 = sum(m.get("utilidad_f", 0) for m in maquinas_tabla2)
        
        # Total General: Subtotal_Tabla1 + Total_Tabla2
        # IMPORTANTE: GastoTransporte NO afecta el total general
        total_general = subtotal_tabla1 + total_tabla2
        
        return {
            "subtotal_tabla1": round(subtotal_tabla1, 2),
            "total_tabla1": round(total_tabla1, 2),
            "total_tabla2": round(total_tabla2, 2),
            "total_general": round(total_general, 2)
        }