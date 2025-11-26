"""
===============================================
CASINOTRACK PRO - ROUTES: REPORTES
Endpoints de generación y gestión de reportes
===============================================
"""

from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date
import os

from app.database import get_db
from app.models.usuario import Usuario
from app.models.reporte import ReporteGuardado
from app.schemas.reporte import (
    ReporteGenerar, ReporteResponse, ReportePreview,
    ReporteListado, ReporteExportar
)
from app.services.reporte_service import ReporteService
from app.services.auditoria_service import AuditoriaService
from app.utils.pdf_generator import generar_pdf_reporte
from app.api.routes.auth import get_current_user

# router = APIRouter(prefix="/reportes", tags=["Reportes"])
router = APIRouter(tags=["Reportes"])


# ===============================================
# ENDPOINTS
# ===============================================

@router.post("/preview", response_model=ReportePreview)
async def generar_preview(
    reporte_data: ReporteGenerar,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Generar vista previa del reporte antes de guardarlo.
    
    Args:
        reporte_data: Datos para generar reporte
        current_user: Usuario actual
        db: Sesión de base de datos
    
    Returns:
        Preview del reporte
    """
    reporte_service = ReporteService(db)
    
    try:
        preview = reporte_service.generar_preview(reporte_data)
        return preview
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/", response_model=ReporteResponse, status_code=status.HTTP_201_CREATED)
async def generar_reporte(
    request: Request,
    reporte_data: ReporteGenerar,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Generar y guardar reporte completo.
    
    Args:
        request: Request de FastAPI
        reporte_data: Datos para generar reporte
        current_user: Usuario actual
        db: Sesión de base de datos
    
    Returns:
        Reporte generado
    """
    reporte_service = ReporteService(db)
    
    try:
        # Generar reporte
        nuevo_reporte = reporte_service.generar_reporte(
            reporte_data,
            current_user.id
        )
        
        # Registrar en auditoría
        auditoria_service = AuditoriaService(db)
        auditoria_service.registrar_generar_reporte(
            usuario_id=current_user.id,
            reporte_id=nuevo_reporte.id,
            fecha_reporte=nuevo_reporte.fecha_reporte,
            total_general=nuevo_reporte.total_general,
            ip_address=request.client.host if request.client else None
        )
        
        return nuevo_reporte
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/", response_model=List[ReporteListado])
async def listar_reportes(
    skip: int = 0,
    limit: int = 100,
    fecha_desde: Optional[date] = None,
    fecha_hasta: Optional[date] = None,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Listar reportes guardados.
    
    Args:
        skip: Registros a saltar
        limit: Límite de registros
        fecha_desde: Fecha desde
        fecha_hasta: Fecha hasta
        current_user: Usuario actual
        db: Sesión de base de datos
    
    Returns:
        Lista de reportes
    """
    reporte_service = ReporteService(db)
    
    reportes = reporte_service.listar_reportes(
        skip=skip,
        limit=limit,
        fecha_desde=fecha_desde,
        fecha_hasta=fecha_hasta
    )
    
    return reportes


@router.get("/{reporte_id}", response_model=ReporteResponse)
async def obtener_reporte(
    reporte_id: int,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtener un reporte por ID.
    
    Args:
        reporte_id: ID del reporte
        current_user: Usuario actual
        db: Sesión de base de datos
    
    Returns:
        Reporte
    """
    reporte_service = ReporteService(db)
    
    try:
        reporte = reporte_service.obtener_reporte(reporte_id)
        return reporte
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.post("/{reporte_id}/exportar-pdf")
async def exportar_pdf(
    reporte_id: int,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Exportar reporte a PDF.
    
    Args:
        reporte_id: ID del reporte
        current_user: Usuario actual
        db: Sesión de base de datos
    
    Returns:
        Archivo PDF
    """
    reporte_service = ReporteService(db)
    
    try:
        reporte = reporte_service.obtener_reporte(reporte_id)
        
        # Preparar datos para PDF
        datos_pdf = reporte.to_dict_completo()
        
        # Generar PDF
        pdf_path = generar_pdf_reporte(datos_pdf, output_dir="/tmp")
        
        # Retornar archivo
        return FileResponse(
            path=pdf_path,
            media_type="application/pdf",
            filename=f"reporte_{reporte.fecha_reporte}_{reporte.numero_recaudo}.pdf"
        )
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al generar PDF: {str(e)}"
        )


@router.post("/{reporte_id}/exportar-excel")
async def exportar_excel(
    reporte_id: int,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Exportar reporte a Excel.
    
    Args:
        reporte_id: ID del reporte
        current_user: Usuario actual
        db: Sesión de base de datos
    
    Returns:
        Archivo Excel
    """
    import openpyxl
    from openpyxl.styles import Font, Alignment, PatternFill
    from datetime import datetime
    
    reporte_service = ReporteService(db)
    
    try:
        reporte = reporte_service.obtener_reporte(reporte_id)
        
        # Crear workbook
        wb = openpyxl.Workbook()
        
        # Hoja 1: Tabla 1
        ws1 = wb.active
        ws1.title = "Tabla 1"
        
        # Encabezados
        ws1['A1'] = "TABLA 1: MÁQUINAS PRINCIPALES"
        ws1['A1'].font = Font(bold=True, size=14)
        
        ws1['A3'] = "Nombre Máquina"
        ws1['B3'] = "Utilidad F"
        
        # Datos
        row = 4
        for maquina in reporte.maquinas_tabla1:
            ws1[f'A{row}'] = maquina.get('nombre')
            ws1[f'B{row}'] = maquina.get('utilidad_f')
            row += 1
        
        # Totales
        ws1[f'A{row}'] = "SUBTOTAL TABLA 1"
        ws1[f'B{row}'] = reporte.subtotal_tabla1
        ws1[f'A{row}'].font = Font(bold=True)
        
        row += 1
        ws1[f'A{row}'] = "(-) GastoTransporte"
        ws1[f'B{row}'] = -reporte.gasto_transporte_aplicado
        
        row += 1
        ws1[f'A{row}'] = "TOTAL TABLA 1"
        ws1[f'B{row}'] = reporte.total_tabla1
        ws1[f'A{row}'].font = Font(bold=True)
        
        # Hoja 2: Tabla 2
        ws2 = wb.create_sheet("Tabla 2")
        ws2['A1'] = "TABLA 2: MÁQUINAS ESPECIALES"
        ws2['A1'].font = Font(bold=True, size=14)
        
        ws2['A3'] = "Nombre Máquina"
        ws2['B3'] = "Utilidad F"
        
        row = 4
        for maquina in reporte.maquinas_tabla2:
            ws2[f'A{row}'] = maquina.get('nombre')
            ws2[f'B{row}'] = maquina.get('utilidad_f')
            row += 1
        
        ws2[f'A{row}'] = "TOTAL TABLA 2"
        ws2[f'B{row}'] = reporte.total_tabla2
        ws2[f'A{row}'].font = Font(bold=True)
        
        # Hoja 3: Resumen
        ws3 = wb.create_sheet("Resumen")
        ws3['A1'] = "RESUMEN DEL REPORTE"
        ws3['A1'].font = Font(bold=True, size=14)
        
        ws3['A3'] = "Fecha de Recaudo:"
        ws3['B3'] = str(reporte.fecha_reporte)
        
        ws3['A4'] = "Número de Recaudo:"
        ws3['B4'] = reporte.numero_recaudo
        
        ws3['A6'] = "TOTAL GENERAL:"
        ws3['B6'] = reporte.total_general
        ws3['A6'].font = Font(bold=True, size=12)
        ws3['B6'].font = Font(bold=True, size=12)
        
        # Guardar archivo
        filename = f"/tmp/reporte_{reporte.fecha_reporte}_{reporte.numero_recaudo}.xlsx"
        wb.save(filename)
        
        return FileResponse(
            path=filename,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            filename=f"reporte_{reporte.fecha_reporte}_{reporte.numero_recaudo}.xlsx"
        )
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al generar Excel: {str(e)}"
        )