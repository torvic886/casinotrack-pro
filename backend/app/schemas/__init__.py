"""
===============================================
CASINOTRACK PRO - SCHEMAS
Importar todos los schemas Pydantic
===============================================
"""

from app.schemas.usuario import (
    UsuarioBase,
    UsuarioCreate,
    UsuarioUpdate,
    UsuarioCambiarPassword,
    UsuarioResponse,
    UsuarioSimple,
    UsuarioListado
)

from app.schemas.maquina import (
    MaquinaBase,
    MaquinaCreate,
    MaquinaUpdate,
    MaquinaResponse,
    MaquinaSimple,
    MaquinaListado,
    MaquinaEstadisticas
)

from app.schemas.recaudo import (
    RecaudoCreate,
    RecaudoCalculo,
    RecaudoResponse,
    RecaudoSimple,
    RecaudoListado,
    RecaudoHistorial
)

from app.schemas.configuracion import (
    ConfiguracionBase,
    ConfiguracionCreate,
    ConfiguracionUpdate,
    ConfiguracionResponse,
    ConfiguracionSimple,
    ConfiguracionVigente,
    ConfiguracionDescuentos
)

from app.schemas.reporte import (
    ReporteGenerar,
    ReporteMaquina,
    ReporteResponse,
    ReporteSimple,
    ReporteListado,
    ReportePreview,
    ReporteExportar
)

from app.schemas.auth import (
    LoginRequest,
    LoginResponse,
    Token,
    TokenData,
    RefreshTokenRequest,
    RefreshTokenResponse,
    UsuarioActual,
    LogoutResponse,
    TokenVerify,
    TokenVerifyResponse
)

# Exportar todos los schemas
__all__ = [
    # Usuario
    "UsuarioBase",
    "UsuarioCreate",
    "UsuarioUpdate",
    "UsuarioCambiarPassword",
    "UsuarioResponse",
    "UsuarioSimple",
    "UsuarioListado",
    
    # Máquina
    "MaquinaBase",
    "MaquinaCreate",
    "MaquinaUpdate",
    "MaquinaResponse",
    "MaquinaSimple",
    "MaquinaListado",
    "MaquinaEstadisticas",
    
    # Recaudo
    "RecaudoCreate",
    "RecaudoCalculo",
    "RecaudoResponse",
    "RecaudoSimple",
    "RecaudoListado",
    "RecaudoHistorial",
    
    # Configuración
    "ConfiguracionBase",
    "ConfiguracionCreate",
    "ConfiguracionUpdate",
    "ConfiguracionResponse",
    "ConfiguracionSimple",
    "ConfiguracionVigente",
    "ConfiguracionDescuentos",
    
    # Reporte
    "ReporteGenerar",
    "ReporteMaquina",
    "ReporteResponse",
    "ReporteSimple",
    "ReporteListado",
    "ReportePreview",
    "ReporteExportar",
    
    # Auth
    "LoginRequest",
    "LoginResponse",
    "Token",
    "TokenData",
    "RefreshTokenRequest",
    "RefreshTokenResponse",
    "UsuarioActual",
    "LogoutResponse",
    "TokenVerify",
    "TokenVerifyResponse"
]