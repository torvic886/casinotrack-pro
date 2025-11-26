"""
===============================================
CASINOTRACK PRO - MODELOS
Importar todos los modelos SQLAlchemy
===============================================
"""

from app.models.usuario import Usuario
from app.models.maquina import Maquina
from app.models.recaudo import Recaudo
from app.models.configuracion import Configuracion
from app.models.reporte import ReporteGuardado
from app.models.historial import HistorialContador
from app.models.auditoria import Auditoria

# Exportar todos los modelos
__all__ = [
    "Usuario",
    "Maquina",
    "Recaudo",
    "Configuracion",
    "ReporteGuardado",
    "HistorialContador",
    "Auditoria"
]