"""
===============================================
CASINOTRACK PRO - MODELO: HISTORIAL CONTADORES
Modelo SQLAlchemy para tabla historial_contadores
===============================================
"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime

from app.database import Base


class HistorialContador(Base):
    """
    Modelo de Historial de Contadores.
    
    Guarda snapshot de los contadores de una máquina antes de cada reinicio.
    Almacena los datos de los 3 recaudos completos del ciclo.
    """
    
    __tablename__ = "historial_contadores"
    
    # ===============================================
    # COLUMNAS
    # ===============================================
    
    id = Column(
        Integer,
        primary_key=True,
        index=True,
        comment="ID único del historial"
    )
    
    maquina_id = Column(
        Integer,
        ForeignKey("maquinas.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="ID de la máquina"
    )
    
    fecha_snapshot = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        index=True,
        comment="Fecha y hora del snapshot"
    )
    
    # ===============================================
    # DATOS DEL RECAUDO 1
    # ===============================================
    
    recaudo1_in = Column(
        Integer,
        nullable=True,
        comment="Contador In del Recaudo 1"
    )
    
    recaudo1_out = Column(
        Integer,
        nullable=True,
        comment="Contador Out del Recaudo 1"
    )
    
    recaudo1_diferencia = Column(
        Integer,
        nullable=True,
        comment="Diferencia del Recaudo 1 (In - Out)"
    )
    
    # ===============================================
    # DATOS DEL RECAUDO 2
    # ===============================================
    
    recaudo2_in = Column(
        Integer,
        nullable=True,
        comment="Contador In del Recaudo 2"
    )
    
    recaudo2_out = Column(
        Integer,
        nullable=True,
        comment="Contador Out del Recaudo 2"
    )
    
    recaudo2_diferencia = Column(
        Integer,
        nullable=True,
        comment="Diferencia del Recaudo 2 (In - Out)"
    )
    
    recaudo2_diferencia_incremental = Column(
        Integer,
        nullable=True,
        comment="Diferencia incremental del Recaudo 2 (Dif_R2 - Dif_R1)"
    )
    
    # ===============================================
    # DATOS DEL RECAUDO 3
    # ===============================================
    
    recaudo3_in = Column(
        Integer,
        nullable=True,
        comment="Contador In del Recaudo 3"
    )
    
    recaudo3_out = Column(
        Integer,
        nullable=True,
        comment="Contador Out del Recaudo 3"
    )
    
    recaudo3_diferencia = Column(
        Integer,
        nullable=True,
        comment="Diferencia del Recaudo 3 (In - Out)"
    )
    
    recaudo3_diferencia_incremental = Column(
        Integer,
        nullable=True,
        comment="Diferencia incremental del Recaudo 3 (Dif_R3 - Dif_R2)"
    )
    
    # ===============================================
    # METADATOS
    # ===============================================
    
    motivo = Column(
        String(50),
        default="reinicio_automatico",
        nullable=False,
        comment="Razón del snapshot: reinicio_automatico, manual, etc."
    )
    
    # ===============================================
    # RELATIONSHIPS
    # ===============================================
    
    # Máquina relacionada
    maquina = relationship(
        "Maquina",
        back_populates="historiales",
        foreign_keys=[maquina_id]
    )
    
    # ===============================================
    # MÉTODOS
    # ===============================================
    
    def __repr__(self) -> str:
        return f"<HistorialContador(id={self.id}, maquina_id={self.maquina_id}, fecha={self.fecha_snapshot})>"
    
    def to_dict(self) -> dict:
        """Convertir historial a diccionario"""
        return {
            "id": self.id,
            "maquina_id": self.maquina_id,
            "maquina_nombre": self.maquina.nombre if self.maquina else None,
            "fecha_snapshot": self.fecha_snapshot.isoformat() if self.fecha_snapshot else None,
            "recaudo1": {
                "in": self.recaudo1_in,
                "out": self.recaudo1_out,
                "diferencia": self.recaudo1_diferencia
            },
            "recaudo2": {
                "in": self.recaudo2_in,
                "out": self.recaudo2_out,
                "diferencia": self.recaudo2_diferencia,
                "diferencia_incremental": self.recaudo2_diferencia_incremental
            },
            "recaudo3": {
                "in": self.recaudo3_in,
                "out": self.recaudo3_out,
                "diferencia": self.recaudo3_diferencia,
                "diferencia_incremental": self.recaudo3_diferencia_incremental
            },
            "motivo": self.motivo
        }
    
    @property
    def total_recaudado_ciclo(self) -> int:
        """Calcular total recaudado en el ciclo completo"""
        total = 0
        
        if self.recaudo1_diferencia:
            total += self.recaudo1_diferencia
        
        if self.recaudo2_diferencia_incremental:
            total += self.recaudo2_diferencia_incremental
        
        if self.recaudo3_diferencia_incremental:
            total += self.recaudo3_diferencia_incremental
        
        return total
    
    @property
    def promedio_recaudo(self) -> float:
        """Calcular promedio de recaudo del ciclo"""
        total = self.total_recaudado_ciclo
        return round(total / 3.0, 2)
    
    @staticmethod
    def crear_desde_recaudos(
        maquina_id: int,
        recaudo1: dict,
        recaudo2: dict,
        recaudo3: dict,
        motivo: str = "reinicio_automatico"
    ) -> dict:
        """
        Crear historial desde datos de recaudos.
        
        Args:
            maquina_id: ID de la máquina
            recaudo1: Datos del Recaudo 1
            recaudo2: Datos del Recaudo 2
            recaudo3: Datos del Recaudo 3
            motivo: Razón del snapshot
        
        Returns:
            Diccionario con datos para crear historial
        """
        return {
            "maquina_id": maquina_id,
            "recaudo1_in": recaudo1.get("contador_in_actual"),
            "recaudo1_out": recaudo1.get("contador_out_actual"),
            "recaudo1_diferencia": recaudo1.get("diferencia_actual"),
            "recaudo2_in": recaudo2.get("contador_in_actual"),
            "recaudo2_out": recaudo2.get("contador_out_actual"),
            "recaudo2_diferencia": recaudo2.get("diferencia_actual"),
            "recaudo2_diferencia_incremental": recaudo2.get("diferencia_incremental"),
            "recaudo3_in": recaudo3.get("contador_in_actual"),
            "recaudo3_out": recaudo3.get("contador_out_actual"),
            "recaudo3_diferencia": recaudo3.get("diferencia_actual"),
            "recaudo3_diferencia_incremental": recaudo3.get("diferencia_incremental"),
            "motivo": motivo
        }