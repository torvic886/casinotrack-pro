"""
===============================================
CASINOTRACK PRO - ROUTES: CONFIGURACIONES
Endpoints de gestión de configuraciones
===============================================
"""

from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List, Optional
from datetime import datetime

from app.database import get_db
from app.models.usuario import Usuario
from app.models.configuracion import Configuracion
from app.schemas.configuracion import (
    ConfiguracionCreate, ConfiguracionUpdate,
    ConfiguracionResponse, ConfiguracionVigente,
    ConfiguracionDescuentos
)
from app.services.auditoria_service import AuditoriaService
from app.api.routes.auth import get_current_user, get_current_admin

# router = APIRouter(prefix="/configuraciones", tags=["Configuraciones"])
router = APIRouter(tags=["Configuraciones"])

# ===============================================
# ENDPOINTS
# ===============================================

@router.get("/", response_model=List[ConfiguracionResponse])
async def listar_configuraciones(
    anio: Optional[int] = None,
    tipo: Optional[str] = None,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Listar configuraciones.
    
    Args:
        anio: Filtrar por año
        tipo: Filtrar por tipo
        current_user: Usuario actual
        db: Sesión de base de datos
    
    Returns:
        Lista de configuraciones
    """
    query = db.query(Configuracion)
    
    if anio:
        query = query.filter(Configuracion.anio_vigencia == anio)
    else:
        # Por defecto, año actual
        query = query.filter(Configuracion.anio_vigencia == datetime.now().year)
    
    if tipo:
        query = query.filter(Configuracion.tipo == tipo)
    
    configs = query.order_by(Configuracion.nombre).all()
    
    return configs


@router.get("/vigentes", response_model=ConfiguracionVigente)
async def obtener_configuraciones_vigentes(
    anio: Optional[int] = None,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtener configuraciones vigentes del año actual o especificado.
    
    Args:
        anio: Año (por defecto año actual)
        current_user: Usuario actual
        db: Sesión de base de datos
    
    Returns:
        Configuraciones vigentes
    """
    if not anio:
        anio = datetime.now().year
    
    # Obtener configuraciones
    gasto_energia = db.query(Configuracion).filter(
        and_(
            Configuracion.nombre == "GastoEnergia",
            Configuracion.anio_vigencia == anio
        )
    ).first()
    
    gasto_transporte = db.query(Configuracion).filter(
        and_(
            Configuracion.nombre == "GastoTransporte",
            Configuracion.anio_vigencia == anio
        )
    ).first()
    
    umbral = db.query(Configuracion).filter(
        and_(
            Configuracion.nombre == "UmbralBajoRendimiento",
            Configuracion.anio_vigencia == anio
        )
    ).first()
    
    if not all([gasto_energia, gasto_transporte, umbral]):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No existen configuraciones completas para el año {anio}"
        )
    
    return ConfiguracionVigente(
        gasto_energia=gasto_energia.valor,
        gasto_transporte=gasto_transporte.valor,
        umbral_bajo_rendimiento=umbral.valor,
        anio=anio
    )


@router.get("/{config_id}", response_model=ConfiguracionResponse)
async def obtener_configuracion(
    config_id: int,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtener una configuración por ID.
    
    Args:
        config_id: ID de la configuración
        current_user: Usuario actual
        db: Sesión de base de datos
    
    Returns:
        Configuración
    """
    config = db.query(Configuracion).filter(Configuracion.id == config_id).first()
    
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Configuración con ID {config_id} no encontrada"
        )
    
    return config


@router.post("/", response_model=ConfiguracionResponse, status_code=status.HTTP_201_CREATED)
async def crear_configuracion(
    request: Request,
    config_data: ConfiguracionCreate,
    current_user: Usuario = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Crear una nueva configuración (solo admin).
    
    Args:
        request: Request de FastAPI
        config_data: Datos de la configuración
        current_user: Usuario actual (admin)
        db: Sesión de base de datos
    
    Returns:
        Configuración creada
    """
    # Verificar que no exista
    config_existente = db.query(Configuracion).filter(
        and_(
            Configuracion.nombre == config_data.nombre,
            Configuracion.anio_vigencia == config_data.anio_vigencia
        )
    ).first()
    
    if config_existente:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Ya existe la configuración '{config_data.nombre}' para el año {config_data.anio_vigencia}"
        )
    
    # Crear configuración
    nueva_config = Configuracion(
        nombre=config_data.nombre,
        valor=config_data.valor,
        descripcion=config_data.descripcion,
        tipo=config_data.tipo,
        anio_vigencia=config_data.anio_vigencia,
        usuario_modificacion_id=current_user.id
    )
    
    db.add(nueva_config)
    db.commit()
    db.refresh(nueva_config)
    
    return nueva_config


@router.put("/{config_id}", response_model=ConfiguracionResponse)
async def actualizar_configuracion(
    request: Request,
    config_id: int,
    config_data: ConfiguracionUpdate,
    current_user: Usuario = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Actualizar una configuración (solo admin).
    
    Args:
        request: Request de FastAPI
        config_id: ID de la configuración
        config_data: Datos a actualizar
        current_user: Usuario actual (admin)
        db: Sesión de base de datos
    
    Returns:
        Configuración actualizada
    """
    config = db.query(Configuracion).filter(Configuracion.id == config_id).first()
    
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Configuración con ID {config_id} no encontrada"
        )
    
    # Guardar valor anterior
    valor_anterior = config.valor
    
    # Actualizar
    config.valor = config_data.valor
    
    if config_data.descripcion is not None:
        config.descripcion = config_data.descripcion
    
    config.usuario_modificacion_id = current_user.id
    config.fecha_modificacion = datetime.now()
    
    db.commit()
    db.refresh(config)
    
    # Registrar en auditoría
    auditoria_service = AuditoriaService(db)
    auditoria_service.registrar_cambio_configuracion(
        usuario_id=current_user.id,
        configuracion_id=config.id,
        nombre_config=config.nombre,
        valor_anterior=valor_anterior,
        valor_nuevo=config.valor,
        ip_address=request.client.host if request.client else None
    )
    
    return config


@router.put("/descuentos/actualizar")
async def actualizar_descuentos(
    request: Request,
    descuentos: ConfiguracionDescuentos,
    current_user: Usuario = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Actualizar GastoEnergia y/o GastoTransporte (solo admin).
    
    Args:
        request: Request de FastAPI
        descuentos: Nuevos valores
        current_user: Usuario actual (admin)
        db: Sesión de base de datos
    
    Returns:
        Confirmación
    """
    auditoria_service = AuditoriaService(db)
    actualizados = []
    
    # Actualizar GastoEnergia
    if descuentos.gasto_energia is not None:
        config = db.query(Configuracion).filter(
            and_(
                Configuracion.nombre == "GastoEnergia",
                Configuracion.anio_vigencia == descuentos.anio
            )
        ).first()
        
        if config:
            valor_anterior = config.valor
            config.valor = descuentos.gasto_energia
            config.usuario_modificacion_id = current_user.id
            config.fecha_modificacion = datetime.now()
            
            auditoria_service.registrar_cambio_configuracion(
                usuario_id=current_user.id,
                configuracion_id=config.id,
                nombre_config="GastoEnergia",
                valor_anterior=valor_anterior,
                valor_nuevo=config.valor,
                ip_address=request.client.host if request.client else None
            )
            
            actualizados.append("GastoEnergia")
    
    # Actualizar GastoTransporte
    if descuentos.gasto_transporte is not None:
        config = db.query(Configuracion).filter(
            and_(
                Configuracion.nombre == "GastoTransporte",
                Configuracion.anio_vigencia == descuentos.anio
            )
        ).first()
        
        if config:
            valor_anterior = config.valor
            config.valor = descuentos.gasto_transporte
            config.usuario_modificacion_id = current_user.id
            config.fecha_modificacion = datetime.now()
            
            auditoria_service.registrar_cambio_configuracion(
                usuario_id=current_user.id,
                configuracion_id=config.id,
                nombre_config="GastoTransporte",
                valor_anterior=valor_anterior,
                valor_nuevo=config.valor,
                ip_address=request.client.host if request.client else None
            )
            
            actualizados.append("GastoTransporte")
    
    db.commit()
    
    return {
        "message": f"Configuraciones actualizadas: {', '.join(actualizados)}",
        "anio": descuentos.anio,
        "actualizados": actualizados
    }