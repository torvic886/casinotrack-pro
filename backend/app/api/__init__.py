"""
===============================================
CASINOTRACK PRO - API PACKAGE
Consolidación de todos los routers
===============================================
"""

from fastapi import APIRouter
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

# ===============================================
# ROUTER PRINCIPAL
# ===============================================

api_router = APIRouter()

# Incluir todos los routers CON prefijos (UNA SOLA VEZ cada uno)
api_router.include_router(auth.router, prefix="/auth")
api_router.include_router(usuarios.router, prefix="/usuarios")
api_router.include_router(maquinas.router, prefix="/maquinas")
api_router.include_router(recaudos.router, prefix="/recaudos")
api_router.include_router(reportes.router, prefix="/reportes")
api_router.include_router(configuraciones.router, prefix="/configuraciones")
api_router.include_router(dashboard.router, prefix="/dashboard")
api_router.include_router(historial.router, prefix="/historial")
api_router.include_router(chat_ia.router, prefix="/chat-ia")

__all__ = ["api_router"]