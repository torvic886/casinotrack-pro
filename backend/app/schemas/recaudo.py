"""
===============================================
CASINOTRACK PRO - SCHEMAS: RECAUDO
Schemas Pydantic para validación de recaudos
===============================================
"""

from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime, date


# ===============================================
# SCHEMA PARA REGISTRAR RECAUDO
# ===============================================

class RecaudoCreate(BaseModel):
    """Schema para registrar un nuevo recaudo"""
    maquina_id: int = Field(..., gt=0, description="ID de la máquina")
    fecha_recaudo: date = Field(..., description="Fecha del recaudo (debe ser domingo)")
    contador_in_actual: int = Field(..., ge=0, description="Contador In actual")
    contador_out_actual: int = Field(..., ge=0, description="Contador Out actual")
    
    @validator("contador_out_actual")
    def validar_in_mayor_out(cls, v, values):
        """Validar que In sea mayor que Out"""
        if "contador_in_actual" in values and v > values["contador_in_actual"]:
            raise ValueError("El contador Out no puede ser mayor que el contador In")
        return v
    
    @validator("fecha_recaudo")
    def validar_fecha(cls, v):
        """Validar que la fecha no sea futura"""
        if v > date.today():
            raise ValueError("La fecha del recaudo no puede ser futura")
        return v


# ===============================================
# SCHEMA PARA CÁLCULO DE RECAUDO
# ===============================================

class RecaudoCalculo(BaseModel):
    """Schema para mostrar cálculos antes de confirmar"""
    maquina_id: int
    maquina_nombre: str
    numero_recaudo: int
    contador_in_anterior: int
    contador_out_anterior: int
    diferencia_anterior: int
    contador_in_actual: int
    contador_out_actual: int
    diferencia_actual: int
    diferencia_incremental: int
    utilidad_bruta: float
    gasto_energia_aplicado: float
    utilidad_neta: float
    utilidad_f: float
    utilidad_j: float
    alerta: Optional[str] = None  # Si hay alguna alerta (valores anormales)
    # NUEVOS CAMPOS (REQUERIDOS POR ANGULAR)
    puede_proceder: bool = True
    mensaje: str = ""
    alertas: list[str] = []   # Lista para múltiples alertas


# ===============================================
# SCHEMA DE RESPUESTA
# ===============================================

class RecaudoResponse(BaseModel):
    """Schema para respuesta de recaudo"""
    id: int
    maquina_id: int
    maquina_nombre: Optional[str] = None
    fecha_recaudo: date
    numero_recaudo: int
    contador_in_anterior: int
    contador_out_anterior: int
    diferencia_anterior: int
    contador_in_actual: int
    contador_out_actual: int
    diferencia_actual: int
    diferencia_incremental: int
    utilidad_bruta: float
    gasto_energia_aplicado: float
    utilidad_neta: float
    utilidad_f: float
    utilidad_j: float
    va_en_tabla2: bool
    usuario_id: Optional[int] = None
    usuario_nombre: Optional[str] = None
    fecha_registro: datetime
    porcentaje_pago: float
    
    class Config:
        from_attributes = True


# ===============================================
# SCHEMA SIMPLIFICADO
# ===============================================

class RecaudoSimple(BaseModel):
    """Schema simplificado de recaudo"""
    id: int
    maquina_nombre: str
    fecha_recaudo: date
    numero_recaudo: int
    diferencia_incremental: int
    utilidad_f: float
    
    class Config:
        from_attributes = True


# ===============================================
# SCHEMA PARA LISTADO
# ===============================================

class RecaudoListado(BaseModel):
    """Schema para listado de recaudos"""
    id: int
    maquina_id: int
    maquina_nombre: Optional[str] = None
    fecha_recaudo: date
    numero_recaudo: int
    diferencia_incremental: int
    utilidad_neta: float
    usuario_nombre: Optional[str] = None
    
    class Config:
        from_attributes = True


# ===============================================
# SCHEMA PARA HISTORIAL DE UNA MÁQUINA
# ===============================================

class RecaudoHistorial(BaseModel):
    """Schema para mostrar historial de recaudos de una máquina"""
    id: int
    fecha_recaudo: date
    numero_recaudo: int
    contador_in_actual: int
    contador_out_actual: int
    diferencia_actual: int
    diferencia_incremental: int
    utilidad_f: float
    utilidad_j: float
    
    class Config:
        from_attributes = True