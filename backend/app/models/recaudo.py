"""
===============================================
CASINOTRACK PRO - MODELO: RECAUDO
Modelo SQLAlchemy para tabla recaudos
===============================================
"""

from sqlalchemy import Column, Integer, Float, Boolean, DateTime, Date, SmallInteger, ForeignKey, CheckConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime, date

from app.database import Base


class Recaudo(Base):
    """
    Modelo de Recaudo de Máquina.
    
    Registra cada recaudo realizado con:
        - Contadores anteriores (para calcular diferencia incremental)
        - Contadores actuales
        - Diferencia incremental (lo que se usa para calcular utilidad)
        - Utilidades calculadas (F y J)
    
    Lógica de diferencia incremental:
        - Recaudo 1: diferencia_incremental = diferencia_actual
        - Recaudo 2: diferencia_incremental = diferencia_R2 - diferencia_R1
        - Recaudo 3: diferencia_incremental = diferencia_R3 - diferencia_R2
    """
    
    __tablename__ = "recaudos"
    
    # ===============================================
    # COLUMNAS
    # ===============================================
    
    id = Column(
        Integer,
        primary_key=True,
        index=True,
        comment="ID único del recaudo"
    )
    
    maquina_id = Column(
        Integer,
        ForeignKey("maquinas.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
        comment="ID de la máquina"
    )
    
    fecha_recaudo = Column(
        Date,
        nullable=False,
        index=True,
        comment="Fecha del recaudo (debe ser domingo)"
    )
    
    numero_recaudo = Column(
        SmallInteger,
        nullable=False,
        index=True,
        comment="Número del recaudo en el ciclo: 1, 2 o 3"
    )
    
    # ===============================================
    # CONTADORES DEL RECAUDO ANTERIOR
    # ===============================================
    
    contador_in_anterior = Column(
        Integer,
        default=0,
        nullable=False,
        comment="Contador In del recaudo anterior"
    )
    
    contador_out_anterior = Column(
        Integer,
        default=0,
        nullable=False,
        comment="Contador Out del recaudo anterior"
    )
    
    diferencia_anterior = Column(
        Integer,
        default=0,
        nullable=False,
        comment="Diferencia del recaudo anterior (In - Out)"
    )
    
    # ===============================================
    # CONTADORES ACTUALES
    # ===============================================
    
    contador_in_actual = Column(
        Integer,
        nullable=False,
        comment="Contador In actual capturado"
    )
    
    contador_out_actual = Column(
        Integer,
        nullable=False,
        comment="Contador Out actual capturado"
    )
    
    diferencia_actual = Column(
        Integer,
        nullable=False,
        comment="Diferencia actual (In - Out)"
    )
    
    # ===============================================
    # DIFERENCIA INCREMENTAL (BASE DEL CÁLCULO)
    # ===============================================
    
    diferencia_incremental = Column(
        Integer,
        nullable=False,
        comment="Diferencia incremental usada para calcular utilidad"
    )
    
    # ===============================================
    # CÁLCULOS DE UTILIDAD
    # ===============================================
    
    utilidad_bruta = Column(
        Float,
        nullable=False,
        comment="Diferencia_incremental × 10"
    )
    
    gasto_energia_aplicado = Column(
        Float,
        default=0.0,
        nullable=False,
        comment="Valor de GastoEnergia descontado (solo Tabla 1)"
    )
    
    utilidad_neta = Column(
        Float,
        nullable=False,
        comment="Utilidad_bruta - gasto_energia_aplicado"
    )
    
    utilidad_f = Column(
        Float,
        nullable=False,
        comment="Utilidad_neta ÷ 2 (SE MUESTRA EN REPORTE)"
    )
    
    utilidad_j = Column(
        Float,
        nullable=False,
        comment="Utilidad_neta ÷ 2 (NO SE MUESTRA, guardado para consultas)"
    )
    
    # ===============================================
    # METADATOS
    # ===============================================
    
    va_en_tabla2 = Column(
        Boolean,
        default=False,
        nullable=False,
        comment="¿Esta máquina fue seleccionada para Tabla 2 en algún reporte?"
    )
    
    usuario_id = Column(
        Integer,
        ForeignKey("usuarios.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
        comment="Usuario que registró el recaudo"
    )
    
    fecha_registro = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        comment="Fecha y hora de registro"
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
            "contador_in_actual >= 0 AND contador_out_actual >= 0",
            name="chk_contadores_positivos"
        ),
        CheckConstraint(
            "contador_in_actual >= contador_out_actual",
            name="chk_in_mayor_out"
        ),
        CheckConstraint(
            "utilidad_bruta >= 0",
            name="chk_utilidad_bruta_positiva"
        ),
    )
    
    # ===============================================
    # RELATIONSHIPS
    # ===============================================
    
    # Máquina relacionada
    maquina = relationship(
        "Maquina",
        back_populates="recaudos",
        foreign_keys=[maquina_id]
    )
    
    # Usuario que registró
    usuario = relationship(
        "Usuario",
        back_populates="recaudos",
        foreign_keys=[usuario_id]
    )
    
    # ===============================================
    # MÉTODOS
    # ===============================================
    
    def __repr__(self) -> str:
        return f"<Recaudo(id={self.id}, maquina_id={self.maquina_id}, recaudo={self.numero_recaudo}, fecha={self.fecha_recaudo})>"
    
    def to_dict(self) -> dict:
        """Convertir recaudo a diccionario"""
        return {
            "id": self.id,
            "maquina_id": self.maquina_id,
            "maquina_nombre": self.maquina.nombre if self.maquina else None,
            "fecha_recaudo": self.fecha_recaudo.isoformat() if self.fecha_recaudo else None,
            "numero_recaudo": self.numero_recaudo,
            "contador_in_anterior": self.contador_in_anterior,
            "contador_out_anterior": self.contador_out_anterior,
            "diferencia_anterior": self.diferencia_anterior,
            "contador_in_actual": self.contador_in_actual,
            "contador_out_actual": self.contador_out_actual,
            "diferencia_actual": self.diferencia_actual,
            "diferencia_incremental": self.diferencia_incremental,
            "utilidad_bruta": round(self.utilidad_bruta, 2),
            "gasto_energia_aplicado": round(self.gasto_energia_aplicado, 2),
            "utilidad_neta": round(self.utilidad_neta, 2),
            "utilidad_f": round(self.utilidad_f, 2),
            "utilidad_j": round(self.utilidad_j, 2),
            "va_en_tabla2": self.va_en_tabla2,
            "usuario_id": self.usuario_id,
            "usuario_nombre": self.usuario.nombre_completo if self.usuario else None,
            "fecha_registro": self.fecha_registro.isoformat() if self.fecha_registro else None
        }
    
    def to_dict_simple(self) -> dict:
        """Convertir a diccionario simplificado (para reportes)"""
        return {
            "id": self.id,
            "maquina_nombre": self.maquina.nombre if self.maquina else None,
            "numero_recaudo": self.numero_recaudo,
            "diferencia_incremental": self.diferencia_incremental,
            "utilidad_f": round(self.utilidad_f, 2),
            "utilidad_j": round(self.utilidad_j, 2)
        }
    
    @property
    def es_recaudo_inicial(self) -> bool:
        """Verificar si es el primer recaudo del ciclo"""
        return self.numero_recaudo == 1
    
    @property
    def es_recaudo_final(self) -> bool:
        """Verificar si es el último recaudo del ciclo"""
        return self.numero_recaudo == 3
    
    @property
    def porcentaje_pago(self) -> float:
        """Calcular porcentaje de pago (Out/In × 100)"""
        if self.contador_in_actual == 0:
            return 0.0
        return round((self.contador_out_actual / self.contador_in_actual) * 100, 2)
    
    @staticmethod
    def calcular_diferencia_incremental(
        numero_recaudo: int,
        diferencia_actual: int,
        diferencia_anterior: int = 0
    ) -> int:
        """
        Calcular diferencia incremental según número de recaudo.
        
        Args:
            numero_recaudo: 1, 2 o 3
            diferencia_actual: Diferencia actual (In - Out)
            diferencia_anterior: Diferencia del recaudo anterior
        
        Returns:
            Diferencia incremental
        """
        if numero_recaudo == 1:
            # Recaudo 1: usa la diferencia directa
            return diferencia_actual
        else:
            # Recaudo 2 y 3: usa diferencia incremental
            return diferencia_actual - diferencia_anterior
    
    @staticmethod
    def calcular_utilidades(
        diferencia_incremental: int,
        gasto_energia: float = 0.0,
        aplica_gasto_energia: bool = True
    ) -> dict:
        """
        Calcular todas las utilidades según reglas de negocio.
        
        Args:
            diferencia_incremental: Diferencia incremental calculada
            gasto_energia: Valor de GastoEnergia vigente
            aplica_gasto_energia: Si aplica GastoEnergia (False para Tabla 2)
        
        Returns:
            Diccionario con todas las utilidades
        """
        # Utilidad bruta = Diferencia_incremental × 10
        utilidad_bruta = diferencia_incremental * 10.0
        
        # Utilidad neta = Bruta - GastoEnergia (si aplica)
        if aplica_gasto_energia:
            utilidad_neta = utilidad_bruta - gasto_energia
        else:
            utilidad_neta = utilidad_bruta
        
        # Dividir en dos partes iguales
        utilidad_f = utilidad_neta / 2.0
        utilidad_j = utilidad_neta / 2.0
        
        return {
            "utilidad_bruta": round(utilidad_bruta, 2),
            "gasto_energia_aplicado": round(gasto_energia, 2) if aplica_gasto_energia else 0.0,
            "utilidad_neta": round(utilidad_neta, 2),
            "utilidad_f": round(utilidad_f, 2),
            "utilidad_j": round(utilidad_j, 2)
        }