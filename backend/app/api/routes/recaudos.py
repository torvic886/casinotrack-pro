"""
===============================================
CASINOTRACK PRO - ROUTES: RECAUDOS
Endpoints de gestión de recaudos
===============================================
"""

from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import List, Optional
from datetime import date

from app.database import get_db
from app.models.usuario import Usuario
from app.models.maquina import Maquina
from app.models.recaudo import Recaudo
from app.schemas.recaudo import (
    RecaudoCreate, RecaudoCalculo, RecaudoResponse,
    RecaudoListado, RecaudoHistorial
)
from app.services.recaudo_service import RecaudoService
from app.services.auditoria_service import AuditoriaService
from app.api.routes.auth import get_current_user

# router = APIRouter(prefix="/recaudos", tags=["Recaudos"])
router = APIRouter(tags=["Recaudos"])


# ===============================================
# ENDPOINTS
# ===============================================

@router.post("/calcular", response_model=RecaudoCalculo)
async def calcular_recaudo(
    recaudo_data: RecaudoCreate,
    aplica_gasto_energia: bool = True,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Calcular valores de un recaudo antes de guardarlo (preview).
    
    Args:
        recaudo_data: Datos del recaudo
        aplica_gasto_energia: Si aplica GastoEnergia
        current_user: Usuario actual
        db: Sesión de base de datos
    
    Returns:
        Cálculos del recaudo
    """
    recaudo_service = RecaudoService(db)
    
    # Obtener máquina
    maquina = db.query(Maquina).filter(Maquina.id == recaudo_data.maquina_id).first()
    
    if not maquina:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Máquina con ID {recaudo_data.maquina_id} no encontrada"
        )
    
    # Validar recaudo
    validacion = recaudo_service.validar_recaudo(
        maquina,
        recaudo_data.fecha_recaudo,
        recaudo_data.contador_in_actual,
        recaudo_data.contador_out_actual
    )
    
    if not validacion["valido"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=validacion["errores"]
        )
    
    # Calcular
    calculo = recaudo_service.calcular_recaudo(
        maquina,
        recaudo_data.fecha_recaudo,
        recaudo_data.contador_in_actual,
        recaudo_data.contador_out_actual,
        aplica_gasto_energia
    )
    
    return calculo


@router.post("/", response_model=RecaudoResponse, status_code=status.HTTP_201_CREATED)
async def registrar_recaudo(
    request: Request,
    recaudo_data: RecaudoCreate,
    aplica_gasto_energia: bool = True,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Registrar un nuevo recaudo.
    
    Args:
        request: Request de FastAPI
        recaudo_data: Datos del recaudo
        aplica_gasto_energia: Si aplica GastoEnergia
        current_user: Usuario actual
        db: Sesión de base de datos
    
    Returns:
        Recaudo registrado
    """
    recaudo_service = RecaudoService(db)
    
    try:
        # Registrar recaudo
        nuevo_recaudo = await recaudo_service.registrar_recaudo(
            recaudo_data,
            current_user.id,
            aplica_gasto_energia
        )
        
        # Registrar en auditoría
        auditoria_service = AuditoriaService(db)
        auditoria_service.registrar_recaudo(
            usuario_id=current_user.id,
            recaudo_id=nuevo_recaudo.id,
            maquina_nombre=nuevo_recaudo.maquina.nombre,
            numero_recaudo=nuevo_recaudo.numero_recaudo,
            utilidad_total=nuevo_recaudo.utilidad_neta,
            ip_address=request.client.host if request.client else None
        )
        
        return nuevo_recaudo
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/", response_model=List[RecaudoListado])
async def listar_recaudos(
    skip: int = 0,
    limit: int = 100,
    maquina_id: Optional[int] = None,
    fecha_desde: Optional[date] = None,
    fecha_hasta: Optional[date] = None,
    numero_recaudo: Optional[int] = None,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Listar recaudos con filtros.
    
    Args:
        skip: Registros a saltar
        limit: Límite de registros
        maquina_id: Filtrar por máquina
        fecha_desde: Fecha desde
        fecha_hasta: Fecha hasta
        numero_recaudo: Filtrar por número de recaudo
        current_user: Usuario actual
        db: Sesión de base de datos
    
    Returns:
        Lista de recaudos
    """
    from sqlalchemy import and_
    
    query = db.query(Recaudo)
    
    if maquina_id:
        query = query.filter(Recaudo.maquina_id == maquina_id)
    
    if fecha_desde:
        query = query.filter(Recaudo.fecha_recaudo >= fecha_desde)
    
    if fecha_hasta:
        query = query.filter(Recaudo.fecha_recaudo <= fecha_hasta)
    
    if numero_recaudo:
        query = query.filter(Recaudo.numero_recaudo == numero_recaudo)
    
    recaudos = query.order_by(desc(Recaudo.fecha_recaudo)).offset(skip).limit(limit).all()
    
    return recaudos


@router.get("/{recaudo_id}", response_model=RecaudoResponse)
async def obtener_recaudo(
    recaudo_id: int,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtener un recaudo por ID.
    
    Args:
        recaudo_id: ID del recaudo
        current_user: Usuario actual
        db: Sesión de base de datos
    
    Returns:
        Recaudo
    """
    recaudo = db.query(Recaudo).filter(Recaudo.id == recaudo_id).first()
    
    if not recaudo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Recaudo con ID {recaudo_id} no encontrado"
        )
    
    return recaudo


@router.get("/maquina/{maquina_id}/historial", response_model=List[RecaudoHistorial])
async def obtener_historial_maquina(
    maquina_id: int,
    limit: int = 10,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtener historial de recaudos de una máquina.
    
    Args:
        maquina_id: ID de la máquina
        limit: Límite de registros
        current_user: Usuario actual
        db: Sesión de base de datos
    
    Returns:
        Historial de recaudos
    """
    maquina = db.query(Maquina).filter(Maquina.id == maquina_id).first()
    
    if not maquina:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Máquina con ID {maquina_id} no encontrada"
        )
    
    recaudos = db.query(Recaudo).filter(
        Recaudo.maquina_id == maquina_id
    ).order_by(desc(Recaudo.fecha_recaudo)).limit(limit).all()
    
    return recaudos


@router.get("/fecha/{fecha}", response_model=List[RecaudoListado])
async def obtener_recaudos_fecha(
    fecha: date,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtener todos los recaudos de una fecha específica.
    
    Args:
        fecha: Fecha del recaudo
        current_user: Usuario actual
        db: Sesión de base de datos
    
    Returns:
        Recaudos de la fecha
    """
    recaudos = db.query(Recaudo).filter(
        Recaudo.fecha_recaudo == fecha
    ).all()
    
    if not recaudos:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No se encontraron recaudos para la fecha {fecha}"
        )
    
    return recaudos