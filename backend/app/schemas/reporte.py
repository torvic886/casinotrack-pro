"""
===============================================
CASINOTRACK PRO - SCHEMAS: REPORTE
Schemas Pydantic para validación de reportes
===============================================
"""

from pydantic import BaseModel, Field, validator
from typing import List, Optional, Any
from datetime import datetime, date


# ===============================================
# SCHEMA PARA GENERAR REPORTE
# ===============================================

class ReporteGenerar(BaseModel):
    """Schema para generar un nuevo reporte"""
    fecha_recaudo: date = Field(..., description="Fecha del recaudo a reportar")
    maquinas_tabla2_ids: List[int] = Field(..., min_items=2, max_items=2, description="IDs de 2 máquinas para Tabla 2")
    
    @validator("maquinas_tabla2_ids")
    def validar_maquinas_diferentes(cls, v):
        """Validar que las 2 máquinas sean diferentes"""
        if len(v) != 2:
            raise ValueError("Debe seleccionar exactamente 2 máquinas para Tabla 2")
        if v[0] == v[1]:
            raise ValueError("Las 2 máquinas deben ser diferentes")
        return v
    
    @validator("fecha_recaudo")
    def validar_fecha(cls, v):
        """Validar que la fecha no sea futura"""
        if v > date.today():
            raise ValueError("La fecha del recaudo no puede ser futura")
        return v


# ===============================================
# SCHEMA PARA MÁQUINA EN REPORTE
# ===============================================

class ReporteMaquina(BaseModel):
    """Schema para una máquina en el reporte"""
    id: int
    nombre: str
    utilidad_f: float


# ===============================================
# SCHEMA DE RESPUESTA COMPLETO
# ===============================================

class ReporteResponse(BaseModel):
    """Schema para respuesta de reporte completo"""
    id: int
    fecha_reporte: date
    numero_recaudo: int
    fecha_generacion: datetime
    
    # Tabla 1
    maquinas_tabla1: List[ReporteMaquina]
    cantidad_maquinas_tabla1: int
    subtotal_tabla1: float
    gasto_transporte_aplicado: float
    total_tabla1: float
    
    # Tabla 2
    maquinas_tabla2: List[ReporteMaquina]
    cantidad_maquinas_tabla2: int
    total_tabla2: float
    
    # Total General
    total_general: float
    
    # Configuraciones
    gasto_energia_vigente: float
    gasto_transporte_vigente: float
    
    # Usuario
    usuario_id: Optional[int] = None
    usuario_nombre: Optional[str] = None
    
    class Config:
        from_attributes = True


# ===============================================
# SCHEMA SIMPLIFICADO
# ===============================================

class ReporteSimple(BaseModel):
    """Schema simplificado de reporte"""
    id: int
    fecha_reporte: date
    numero_recaudo: int
    total_general: float
    fecha_generacion: datetime
    
    class Config:
        from_attributes = True


# ===============================================
# SCHEMA PARA LISTADO
# ===============================================

class ReporteListado(BaseModel):
    """Schema para listado de reportes"""
    id: int
    fecha_reporte: date
    numero_recaudo: int
    total_general: float
    fecha_generacion: datetime
    usuario_nombre: Optional[str] = None
    
    class Config:
        from_attributes = True


# ===============================================
# SCHEMA PARA PREVIEW DE REPORTE
# ===============================================

class ReportePreview(BaseModel):
    """Schema para vista previa antes de generar reporte"""
    fecha_recaudo: date
    numero_recaudo: int
    
    # Tabla 1
    maquinas_tabla1: List[ReporteMaquina]
    subtotal_tabla1: float
    gasto_energia_total_aplicado: float
    gasto_transporte_aplicado: float
    total_tabla1: float
    
    # Tabla 2
    maquinas_tabla2: List[ReporteMaquina]
    total_tabla2: float
    
    # Total General
    total_general: float
    
    # Configuraciones
    gasto_energia_vigente: float
    gasto_transporte_vigente: float


# ===============================================
# SCHEMA PARA EXPORTAR
# ===============================================

class ReporteExportar(BaseModel):
    """Schema para exportar reporte"""
    reporte_id: int = Field(..., gt=0, description="ID del reporte a exportar")
    formato: str = Field(..., description="Formato: pdf o excel")
    
    @validator("formato")
    def validar_formato(cls, v):
        """Validar formato de exportación"""
        if v.lower() not in ["pdf", "excel"]:
            raise ValueError("El formato debe ser 'pdf' o 'excel'")
        return v.lower()