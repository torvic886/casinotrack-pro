"""
===============================================
CASINOTRACK PRO - SCHEMAS: CONFIGURACIÓN
Schemas Pydantic para validación de configuraciones
===============================================
"""

from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime


# ===============================================
# SCHEMAS BASE
# ===============================================

class ConfiguracionBase(BaseModel):
    """Schema base para Configuración"""
    nombre: str = Field(..., min_length=1, max_length=100, description="Nombre de la configuración")
    valor: float = Field(..., ge=0, description="Valor de la configuración")
    descripcion: Optional[str] = Field(None, description="Descripción de la configuración")
    tipo: Optional[str] = Field(None, max_length=50, description="Tipo: descuento, general, sistema")
    anio_vigencia: int = Field(..., ge=2020, le=2100, description="Año de vigencia")
    
    @validator("tipo")
    def validar_tipo(cls, v):
        """Validar que el tipo sea válido"""
        if v is not None and v not in ["descuento", "general", "sistema"]:
            raise ValueError("El tipo debe ser 'descuento', 'general' o 'sistema'")
        return v


# ===============================================
# SCHEMA PARA CREAR CONFIGURACIÓN
# ===============================================

class ConfiguracionCreate(ConfiguracionBase):
    """Schema para crear una nueva configuración"""
    pass


# ===============================================
# SCHEMA PARA ACTUALIZAR CONFIGURACIÓN
# ===============================================

class ConfiguracionUpdate(BaseModel):
    """Schema para actualizar una configuración existente"""
    valor: float = Field(..., ge=0, description="Nuevo valor")
    descripcion: Optional[str] = None
    
    @validator("valor")
    def validar_valor_razonable(cls, v):
        """Validar que el valor sea razonable"""
        if v > 10000000:  # 10 millones
            raise ValueError("El valor parece demasiado alto, verifica que sea correcto")
        return v


# ===============================================
# SCHEMA DE RESPUESTA
# ===============================================

class ConfiguracionResponse(ConfiguracionBase):
    """Schema para respuesta de configuración"""
    id: int
    fecha_modificacion: datetime
    usuario_modificacion_id: Optional[int] = None
    usuario_modificacion_nombre: Optional[str] = None
    
    class Config:
        from_attributes = True


# ===============================================
# SCHEMA SIMPLIFICADO
# ===============================================

class ConfiguracionSimple(BaseModel):
    """Schema simplificado de configuración"""
    id: int
    nombre: str
    valor: float
    anio_vigencia: int
    
    class Config:
        from_attributes = True


# ===============================================
# SCHEMA PARA CONFIGURACIONES VIGENTES
# ===============================================

class ConfiguracionVigente(BaseModel):
    """Schema para configuraciones del año actual"""
    gasto_energia: float = Field(..., description="GastoEnergia vigente")
    gasto_transporte: float = Field(..., description="GastoTransporte vigente")
    umbral_bajo_rendimiento: float = Field(..., description="Umbral de bajo rendimiento")
    anio: int = Field(..., description="Año de vigencia")


# ===============================================
# SCHEMA PARA MODIFICAR DESCUENTOS
# ===============================================

class ConfiguracionDescuentos(BaseModel):
    """Schema para modificar descuentos anuales"""
    gasto_energia: Optional[float] = Field(None, ge=0, description="Nuevo GastoEnergia")
    gasto_transporte: Optional[float] = Field(None, ge=0, description="Nuevo GastoTransporte")
    anio: int = Field(..., ge=2020, le=2100, description="Año de vigencia")
    
    @validator("gasto_energia", "gasto_transporte")
    def validar_valores(cls, v):
        """Validar que los valores sean razonables"""
        if v is not None:
            if v < 1000:
                raise ValueError("El valor parece muy bajo, verifica que sea correcto")
            if v > 1000000:
                raise ValueError("El valor parece muy alto, verifica que sea correcto")
        return v