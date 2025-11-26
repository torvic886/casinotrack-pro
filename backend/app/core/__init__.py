"""
===============================================
CASINOTRACK PRO - CORE PACKAGE
Funcionalidades principales del sistema
===============================================
"""

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    verify_token,
    get_usuario_from_token,
    generate_tokens
)

from app.core.email import (
    email_service,
    send_alerta_reinicio_contadores,
    send_alerta_bajo_rendimiento,
    send_reporte_generado,
    test_email_connection
)

__all__ = [
    # Security
    "hash_password",
    "verify_password",
    "create_access_token",
    "create_refresh_token",
    "verify_token",
    "get_usuario_from_token",
    "generate_tokens",
    
    # Email
    "email_service",
    "send_alerta_reinicio_contadores",
    "send_alerta_bajo_rendimiento",
    "send_reporte_generado",
    "test_email_connection",
]