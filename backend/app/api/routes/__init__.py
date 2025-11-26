"""
===============================================
CASINOTRACK PRO - ROUTES PACKAGE
Todos los endpoints de la API
===============================================
"""

from app.api.routes import (
    auth,
    usuarios,
    maquinas,
    recaudos,
    reportes,
    configuraciones,
    dashboard,
    historial,
    chat_ia
)

__all__ = [
    "auth",
    "usuarios",
    "maquinas",
    "recaudos",
    "reportes",
    "configuraciones",
    "dashboard",
    "historial",
    "chat_ia",
]