"""
===============================================
CASINOTRACK PRO - MODELO: MÁQUINA
Modelo SQLAlchemy para tabla maquinas
===============================================
"""

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Date, SmallInteger, CheckConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime, date

from app.database import Base


class Maquina(Base):
    """
    Modelo de Máquina Tragamonedas.
    
    Gestiona el ciclo de 3 recaudos:
        - numero_recaudos = 0: Sin recaudos o recién reiniciada
        - numero_recaudos = 1: Primer recaudo completado
        - numero_recaudos = 2: Segundo recaudo completado
        - numero_recaudos = 3: Tercer recaudo completado (siguiente es reinicio)
    """
    
    __tablename__ = "maquinas"
    
    # ===============================================
    # COLUMNAS
    # ===============================================
    
    id = Column(
        Integer,
        primary_key=True,
        index=True,
        comment="ID único de la máquina"
    )
    
    nombre = Column(
        String(100),
        unique=True,
        nullable=False,
        index=True,
        comment="Nombre único de la máquina"
    )
    
    contador_in = Column(
        Integer,
        default=0,
        nullable=False,
        comment="Contador de dinero ingresado (billetero)"
    )
    
    contador_out = Column(
        Integer,
        default=0,
        nullable=False,
        comment="Contador de dinero pagado (premios)"
    )
    
    numero_recaudos = Column(
        SmallInteger,
        default=0,
        nullable=False,
        index=True,
        comment="Número de recaudos en el ciclo actual (0-3)"
    )
    
    activa = Column(
        Boolean,
        default=True,
        nullable=False,
        index=True,
        comment="Máquina activa (true) o desactivada (false)"
    )
    
    fecha_creacion = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        comment="Fecha de creación de la máquina"
    )
    
    fecha_ultimo_recaudo = Column(
        Date,
        nullable=True,
        index=True,
        comment="Fecha del último recaudo registrado"
    )
    
    # ===============================================
    # CONSTRAINTS
    # ===============================================
    
    __table_args__ = (
        CheckConstraint(
            "numero_recaudos IN (0, 1, 2, 3)",
            name="chk_numero_recaudos"
        ),
        CheckConstraint(
            "contador_in >= 0",
            name="chk_contador_in_positivo"
        ),
        CheckConstraint(
            "contador_out >= 0",
            name="chk_contador_out_positivo"
        ),
        CheckConstraint(
            "contador_in >= contador_out",
            name="chk_in_mayor_out"
        ),
        CheckConstraint(
            "LENGTH(nombre) >= 2",
            name="chk_nombre_length"
        ),
    )
    
    # ===============================================
    # RELATIONSHIPS
    # ===============================================
    
    # Recaudos de esta máquina
    recaudos = relationship(
        "Recaudo",
        back_populates="maquina",
        foreign_keys="Recaudo.maquina_id",
        cascade="all, delete-orphan"
    )
    
    # Historial de contadores
    historiales = relationship(
        "HistorialContador",
        back_populates="maquina",
        foreign_keys="HistorialContador.maquina_id",
        cascade="all, delete-orphan"
    )
    
    # ===============================================
    # MÉTODOS
    # ===============================================
    
    def __repr__(self) -> str:
        return f"<Maquina(id={self.id}, nombre='{self.nombre}', recaudos={self.numero_recaudos}/3)>"
    
    def to_dict(self) -> dict:
        """Convertir máquina a diccionario"""
        return {
            "id": self.id,
            "nombre": self.nombre,
            "contador_in": self.contador_in,
            "contador_out": self.contador_out,
            "diferencia_actual": self.diferencia_actual,
            "numero_recaudos": self.numero_recaudos,
            "estado_ciclo": self.estado_ciclo,
            "activa": self.activa,
            "fecha_creacion": self.fecha_creacion.isoformat() if self.fecha_creacion else None,
            "fecha_ultimo_recaudo": self.fecha_ultimo_recaudo.isoformat() if self.fecha_ultimo_recaudo else None
        }
    
    @property
    def diferencia_actual(self) -> int:
        """Calcular diferencia actual (In - Out)"""
        return self.contador_in - self.contador_out
    
    @property
    def estado_ciclo(self) -> str:
        """Obtener estado legible del ciclo de recaudos"""
        estados = {
            0: "Pendiente Recaudo 1",
            1: "Pendiente Recaudo 2",
            2: "Pendiente Recaudo 3",
            3: "Completado (Reinicio pendiente)"
        }
        return estados.get(self.numero_recaudos, "Desconocido")
    
    @property
    def proximo_recaudo(self) -> int:
        """Obtener número del próximo recaudo"""
        if self.numero_recaudos >= 3:
            return 1  # Reinicio, vuelve a Recaudo 1
        return self.numero_recaudos + 1
    
    @property
    def requiere_reinicio(self) -> bool:
        """Verificar si la máquina requiere reinicio de contadores"""
        return self.numero_recaudos >= 3
    
    @property
    def puede_recaudar(self) -> bool:
        """Verificar si la máquina puede ser recaudada"""
        return self.activa and not self.requiere_reinicio
    
    def reiniciar_contadores(self) -> None:
        """Reiniciar contadores después del Recaudo 3"""
        self.contador_in = 0
        self.contador_out = 0
        self.numero_recaudos = 0
    
    def incrementar_recaudo(self) -> None:
        """Incrementar número de recaudos"""
        if self.numero_recaudos < 3:
            self.numero_recaudos += 1
    
    def actualizar_contadores(self, contador_in: int, contador_out: int) -> None:
        """Actualizar contadores de la máquina"""
        self.contador_in = contador_in
        self.contador_out = contador_out
        self.fecha_ultimo_recaudo = date.today()
    
    @property
    def porcentaje_pago(self) -> float:
        """Calcular porcentaje de pago (Out/In × 100)"""
        if self.contador_in == 0:
            return 0.0
        return round((self.contador_out / self.contador_in) * 100, 2)
    
    @property
    def esta_activa(self) -> bool:
        """Propiedad para verificar si la máquina está activa"""
        return self.activa is True