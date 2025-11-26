"""
===============================================
CASINOTRACK PRO - SCHEMAS: MÁQUINA
Schemas Pydantic para validación de máquinas
===============================================
"""

from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime, date


# ===============================================
# SCHEMAS BASE
# ===============================================

class MaquinaBase(BaseModel):
    """Schema base para Máquina"""
    nombre: str = Field(..., min_length=2, max_length=100, description="Nombre de la máquina")
    
    @validator("nombre")
    def validar_nombre(cls, v):
        """Validar formato del nombre"""
        if not v.strip():
            raise ValueError("El nombre no puede estar vacío")
        return v.strip()


# ===============================================
# SCHEMA PARA CREAR MÁQUINA
# ===============================================

class MaquinaCreate(MaquinaBase):
    """Schema para crear una nueva máquina"""
    activa: Optional[bool] = Field(default=True, description="Máquina activa")


# ===============================================
# SCHEMA PARA ACTUALIZAR MÁQUINA
# ===============================================

class MaquinaUpdate(BaseModel):
    """Schema para actualizar una máquina existente"""
    nombre: Optional[str] = Field(None, min_length=2, max_length=100)
    activa: Optional[bool] = None
    
    @validator("nombre")
    def validar_nombre(cls, v):
        """Validar formato del nombre"""
        if v is not None and not v.strip():
            raise ValueError("El nombre no puede estar vacío")
        return v.strip() if v else v


# ===============================================
# SCHEMA DE RESPUESTA
# ===============================================

class MaquinaResponse(MaquinaBase):
    """Schema para respuesta de máquina"""
    id: int
    contador_in: int
    contador_out: int
    diferencia_actual: int
    numero_recaudos: int
    estado_ciclo: str
    proximo_recaudo: int
    activa: bool
    fecha_creacion: datetime
    fecha_ultimo_recaudo: Optional[date] = None
    requiere_reinicio: bool
    puede_recaudar: bool
    porcentaje_pago: float
    
    class Config:
        from_attributes = True


# ===============================================
# SCHEMA SIMPLIFICADO
# ===============================================

class MaquinaSimple(BaseModel):
    """Schema simplificado de máquina (para listas)"""
    id: int
    nombre: str
    numero_recaudos: int
    estado_ciclo: str
    activa: bool
    
    class Config:
        from_attributes = True


# ===============================================
# SCHEMA PARA LISTADO CON FILTROS
# ===============================================

class MaquinaListado(BaseModel):
    """Schema para listado de máquinas"""
    id: int
    nombre: str
    contador_in: int
    contador_out: int
    diferencia_actual: int
    numero_recaudos: int
    estado_ciclo: str
    activa: bool
    fecha_ultimo_recaudo: Optional[date] = None
    
    class Config:
        from_attributes = True


# ===============================================
# SCHEMA PARA ESTADÍSTICAS
# ===============================================

class MaquinaEstadisticas(BaseModel):
    """Schema para estadísticas de una máquina"""
    id: int
    nombre: str
    total_recaudos: int
    promedio_utilidad: float
    ultimo_recaudo_fecha: Optional[date] = None
    tendencia: str  # 'creciente', 'decreciente', 'estable'
    
    class Config:
        from_attributes = True