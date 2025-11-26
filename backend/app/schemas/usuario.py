"""
===============================================
CASINOTRACK PRO - SCHEMAS: USUARIO
Schemas Pydantic para validación de usuarios
===============================================
"""

from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional
from datetime import datetime


# ===============================================
# SCHEMAS BASE
# ===============================================

class UsuarioBase(BaseModel):
    """Schema base para Usuario"""
    username: str = Field(..., min_length=3, max_length=50, description="Nombre de usuario")
    email: Optional[EmailStr] = Field(None, description="Email del usuario")
    nombre_completo: Optional[str] = Field(None, max_length=100, description="Nombre completo")
    rol: str = Field(..., description="Rol del usuario: admin o usuario")
    
    @validator("rol")
    def validar_rol(cls, v):
        """Validar que el rol sea válido"""
        if v not in ["admin", "usuario"]:
            raise ValueError("El rol debe ser 'admin' o 'usuario'")
        return v
    
    @validator("username")
    def validar_username(cls, v):
        """Validar formato del username"""
        if not v.replace("_", "").replace("-", "").isalnum():
            raise ValueError("El username solo puede contener letras, números, guiones y guiones bajos")
        return v.lower()


# ===============================================
# SCHEMA PARA CREAR USUARIO
# ===============================================

class UsuarioCreate(UsuarioBase):
    """Schema para crear un nuevo usuario"""
    password: str = Field(..., min_length=6, max_length=100, description="Contraseña")
    
    @validator("password")
    def validar_password(cls, v):
        """Validar fortaleza de la contraseña"""
        if len(v) < 6:
            raise ValueError("La contraseña debe tener al menos 6 caracteres")
        
        # Opcional: Validaciones más estrictas
        # if not any(c.isupper() for c in v):
        #     raise ValueError("La contraseña debe contener al menos una mayúscula")
        # if not any(c.isdigit() for c in v):
        #     raise ValueError("La contraseña debe contener al menos un número")
        
        return v


# ===============================================
# SCHEMA PARA ACTUALIZAR USUARIO
# ===============================================

class UsuarioUpdate(BaseModel):
    """Schema para actualizar un usuario existente"""
    email: Optional[EmailStr] = None
    nombre_completo: Optional[str] = Field(None, max_length=100)
    rol: Optional[str] = None
    activo: Optional[bool] = None
    
    @validator("rol")
    def validar_rol(cls, v):
        """Validar que el rol sea válido"""
        if v is not None and v not in ["admin", "usuario"]:
            raise ValueError("El rol debe ser 'admin' o 'usuario'")
        return v


# ===============================================
# SCHEMA PARA CAMBIAR CONTRASEÑA
# ===============================================

class UsuarioCambiarPassword(BaseModel):
    """Schema para cambiar contraseña"""
    password_actual: str = Field(..., description="Contraseña actual")
    password_nueva: str = Field(..., min_length=6, max_length=100, description="Nueva contraseña")
    password_confirmacion: str = Field(..., description="Confirmación de nueva contraseña")
    
    @validator("password_confirmacion")
    def validar_passwords_coinciden(cls, v, values):
        """Validar que las contraseñas coincidan"""
        if "password_nueva" in values and v != values["password_nueva"]:
            raise ValueError("Las contraseñas no coinciden")
        return v
    
    @validator("password_nueva")
    def validar_password_diferente(cls, v, values):
        """Validar que la nueva contraseña sea diferente a la actual"""
        if "password_actual" in values and v == values["password_actual"]:
            raise ValueError("La nueva contraseña debe ser diferente a la actual")
        return v


# ===============================================
# SCHEMA DE RESPUESTA
# ===============================================

class UsuarioResponse(UsuarioBase):
    """Schema para respuesta de usuario (sin password)"""
    id: int
    activo: bool
    fecha_creacion: datetime
    
    class Config:
        from_attributes = True  # Antes era orm_mode en Pydantic v1


# ===============================================
# SCHEMA SIMPLIFICADO
# ===============================================

class UsuarioSimple(BaseModel):
    """Schema simplificado de usuario (para relaciones)"""
    id: int
    username: str
    nombre_completo: Optional[str] = None
    rol: str
    
    class Config:
        from_attributes = True


# ===============================================
# SCHEMA PARA LISTADO
# ===============================================

class UsuarioListado(BaseModel):
    """Schema para listado de usuarios"""
    id: int
    username: str
    nombre_completo: Optional[str] = None
    email: Optional[str] = None
    rol: str
    activo: bool
    fecha_creacion: datetime
    
    class Config:
        from_attributes = True