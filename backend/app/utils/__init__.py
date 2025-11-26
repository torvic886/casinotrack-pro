"""
===============================================
CASINOTRACK PRO - UTILS PACKAGE
Utilidades y funciones auxiliares
===============================================
"""

from app.utils.calculadora import (
    calcular_diferencia,
    calcular_diferencia_incremental,
    calcular_utilidad_bruta,
    calcular_utilidad_neta,
    calcular_utilidades_completas,
    calcular_totales_reporte,
    calcular_promedio,
    calcular_tendencia,
    calcular_porcentaje_cambio,
    formatear_moneda,
    formatear_porcentaje
)

from app.utils.validaciones import (
    es_domingo,
    validar_fecha_recaudo,
    validar_contadores,
    validar_username,
    validar_password,
    validar_email,
    validar_id_positivo,
    sanitizar_texto
)

from app.utils.pdf_generator import PDFGenerator, generar_pdf_reporte

__all__ = [
    # Calculadora
    "calcular_diferencia",
    "calcular_diferencia_incremental",
    "calcular_utilidad_bruta",
    "calcular_utilidad_neta",
    "calcular_utilidades_completas",
    "calcular_totales_reporte",
    "calcular_promedio",
    "calcular_tendencia",
    "calcular_porcentaje_cambio",
    "formatear_moneda",
    "formatear_porcentaje",
    
    # Validaciones
    "es_domingo",
    "validar_fecha_recaudo",
    "validar_contadores",
    "validar_username",
    "validar_password",
    "validar_email",
    "validar_id_positivo",
    "sanitizar_texto",
    
    # PDF Generator
    "PDFGenerator",
    "generar_pdf_reporte",
]