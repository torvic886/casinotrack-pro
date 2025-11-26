"""
===============================================
CASINOTRACK PRO - SCHEMAS: AUTENTICACIÓN
Schemas Pydantic para autenticación y tokens
===============================================
"""

from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime


# ===============================================
# SCHEMA PARA LOGIN
# ===============================================

class LoginRequest(BaseModel):
    """Schema para solicitud de login"""
    username: str = Field(..., min_length=3, max_length=50, description="Nombre de usuario")
    password: str = Field(..., min_length=6, description="Contraseña")
    
    @validator("username")
    def validar_username(cls, v):
        """Normalizar username"""
        return v.lower().strip()


# ===============================================
# SCHEMA PARA RESPUESTA DE LOGIN
# ===============================================

class LoginResponse(BaseModel):
    """Schema para respuesta de login exitoso"""
    access_token: str = Field(..., description="Token de acceso JWT")
    refresh_token: str = Field(..., description="Token de refresh")
    token_type: str = Field(default="bearer", description="Tipo de token")
    expires_in: int = Field(..., description="Tiempo de expiración en segundos")
    usuario: dict = Field(..., description="Información del usuario")


# ===============================================
# SCHEMA PARA TOKEN
# ===============================================

class Token(BaseModel):
    """Schema para token JWT"""
    access_token: str
    token_type: str = "bearer"


# ===============================================
# SCHEMA PARA DATOS DEL TOKEN
# ===============================================

class TokenData(BaseModel):
    """Schema para datos extraídos del token"""
    usuario_id: Optional[int] = None
    username: Optional[str] = None
    rol: Optional[str] = None
    exp: Optional[datetime] = None


# ===============================================
# SCHEMA PARA REFRESH TOKEN
# ===============================================

class RefreshTokenRequest(BaseModel):
    """Schema para solicitud de refresh token"""
    refresh_token: str = Field(..., description="Token de refresh")


class RefreshTokenResponse(BaseModel):
    """Schema para respuesta de refresh token"""
    access_token: str = Field(..., description="Nuevo token de acceso")
    token_type: str = Field(default="bearer", description="Tipo de token")
    expires_in: int = Field(..., description="Tiempo de expiración en segundos")


# ===============================================
# SCHEMA PARA USUARIO ACTUAL
# ===============================================

class UsuarioActual(BaseModel):
    """Schema para información del usuario actual (desde token)"""
    id: int
    username: str
    rol: str
    nombre_completo: Optional[str] = None
    email: Optional[str] = None
    activo: bool
    es_admin: bool
    
    class Config:
        from_attributes = True


# ===============================================
# SCHEMA PARA LOGOUT
# ===============================================

class LogoutResponse(BaseModel):
    """Schema para respuesta de logout"""
    message: str = Field(default="Sesión cerrada exitosamente")
    timestamp: datetime = Field(default_factory=datetime.now)


# ===============================================
# SCHEMA PARA VERIFICAR TOKEN
# ===============================================

class TokenVerify(BaseModel):
    """Schema para verificar validez de token"""
    token: str = Field(..., description="Token a verificar")


class TokenVerifyResponse(BaseModel):
    """Schema para respuesta de verificación"""
    valid: bool = Field(..., description="Si el token es válido")
    usuario_id: Optional[int] = None
    username: Optional[str] = None
    rol: Optional[str] = None
    expires_at: Optional[datetime] = None