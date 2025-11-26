"""
===============================================
CASINOTRACK PRO - ROUTES: MÁQUINAS
Endpoints de gestión de máquinas
===============================================
"""

from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.models.usuario import Usuario
from app.models.maquina import Maquina
from app.schemas.maquina import (
    MaquinaCreate, MaquinaUpdate, MaquinaResponse,
    MaquinaListado, MaquinaSimple
)
from app.services.auditoria_service import AuditoriaService
from app.api.routes.auth import get_current_user, get_current_admin

# router = APIRouter(prefix="/maquinas", tags=["Máquinas"])
router = APIRouter(tags=["Máquinas"])


# ===============================================
# ENDPOINTS
# ===============================================

@router.get("/", response_model=List[MaquinaListado])
async def listar_maquinas(
    skip: int = 0,
    limit: int = 100,
    activa: Optional[bool] = None,
    numero_recaudos: Optional[int] = None,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Listar todas las máquinas.
    
    Args:
        skip: Registros a saltar
        limit: Límite de registros
        activa: Filtrar por estado activo
        numero_recaudos: Filtrar por número de recaudos
        current_user: Usuario actual
        db: Sesión de base de datos
    
    Returns:
        Lista de máquinas
    """
    query = db.query(Maquina)
    
    if activa is not None:
        query = query.filter(Maquina.activa == activa)
    
    if numero_recaudos is not None:
        query = query.filter(Maquina.numero_recaudos == numero_recaudos)
    
    maquinas = query.order_by(Maquina.nombre).offset(skip).limit(limit).all()
    
    return maquinas


@router.get("/simple", response_model=List[MaquinaSimple])
async def listar_maquinas_simple(
    activa: Optional[bool] = True,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Listar máquinas en formato simplificado (para selects).
    
    Args:
        activa: Filtrar por estado activo
        current_user: Usuario actual
        db: Sesión de base de datos
    
    Returns:
        Lista simplificada de máquinas
    """
    query = db.query(Maquina)
    
    if activa is not None:
        query = query.filter(Maquina.activa == activa)
    
    maquinas = query.order_by(Maquina.nombre).all()
    
    return maquinas


@router.get("/{maquina_id}", response_model=MaquinaResponse)
async def obtener_maquina(
    maquina_id: int,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtener una máquina por ID.
    
    Args:
        maquina_id: ID de la máquina
        current_user: Usuario actual
        db: Sesión de base de datos
    
    Returns:
        Máquina
    """
    maquina = db.query(Maquina).filter(Maquina.id == maquina_id).first()
    
    if not maquina:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Máquina con ID {maquina_id} no encontrada"
        )
    
    return maquina


@router.post("/", response_model=MaquinaResponse, status_code=status.HTTP_201_CREATED)
async def crear_maquina(
    request: Request,
    maquina_data: MaquinaCreate,
    current_user: Usuario = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Crear una nueva máquina (solo admin).
    
    Args:
        request: Request de FastAPI
        maquina_data: Datos de la máquina
        current_user: Usuario actual (admin)
        db: Sesión de base de datos
    
    Returns:
        Máquina creada
    """
    # Verificar que no exista el nombre
    maquina_existente = db.query(Maquina).filter(
        Maquina.nombre == maquina_data.nombre
    ).first()
    
    if maquina_existente:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Ya existe una máquina con el nombre '{maquina_data.nombre}'"
        )
    
    # Crear máquina
    nueva_maquina = Maquina(
        nombre=maquina_data.nombre,
        activa=maquina_data.activa
    )
    
    db.add(nueva_maquina)
    db.commit()
    db.refresh(nueva_maquina)
    
    # Registrar en auditoría
    auditoria_service = AuditoriaService(db)
    auditoria_service.registrar_crear_maquina(
        usuario_id=current_user.id,
        maquina_id=nueva_maquina.id,
        nombre_maquina=nueva_maquina.nombre,
        ip_address=request.client.host if request.client else None
    )
    
    return nueva_maquina


@router.put("/{maquina_id}", response_model=MaquinaResponse)
async def actualizar_maquina(
    request: Request,
    maquina_id: int,
    maquina_data: MaquinaUpdate,
    current_user: Usuario = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Actualizar una máquina (solo admin).
    
    Args:
        request: Request de FastAPI
        maquina_id: ID de la máquina
        maquina_data: Datos a actualizar
        current_user: Usuario actual (admin)
        db: Sesión de base de datos
    
    Returns:
        Máquina actualizada
    """
    maquina = db.query(Maquina).filter(Maquina.id == maquina_id).first()
    
    if not maquina:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Máquina con ID {maquina_id} no encontrada"
        )
    
    # Guardar datos anteriores
    datos_anteriores = maquina.to_dict()
    
    # Actualizar campos
    if maquina_data.nombre is not None:
        # Verificar que no exista otro con el mismo nombre
        nombre_existente = db.query(Maquina).filter(
            Maquina.nombre == maquina_data.nombre,
            Maquina.id != maquina_id
        ).first()
        
        if nombre_existente:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Ya existe otra máquina con el nombre '{maquina_data.nombre}'"
            )
        
        maquina.nombre = maquina_data.nombre
    
    if maquina_data.activa is not None:
        maquina.activa = maquina_data.activa
    
    db.commit()
    db.refresh(maquina)
    
    # Registrar en auditoría
    auditoria_service = AuditoriaService(db)
    auditoria_service.registrar_accion(
        accion="editar_maquina",
        usuario_id=current_user.id,
        tabla_afectada="maquinas",
        registro_afectado_id=maquina.id,
        datos_anteriores=datos_anteriores,
        datos_nuevos=maquina.to_dict(),
        ip_address=request.client.host if request.client else None
    )
    
    return maquina


@router.delete("/{maquina_id}", status_code=status.HTTP_204_NO_CONTENT)
async def eliminar_maquina(
    request: Request,
    maquina_id: int,
    current_user: Usuario = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Desactivar una máquina (no se elimina físicamente, solo admin).
    
    Args:
        request: Request de FastAPI
        maquina_id: ID de la máquina
        current_user: Usuario actual (admin)
        db: Sesión de base de datos
    """
    maquina = db.query(Maquina).filter(Maquina.id == maquina_id).first()
    
    if not maquina:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Máquina con ID {maquina_id} no encontrada"
        )
    
    # Verificar si tiene recaudos
    from app.models.recaudo import Recaudo
    tiene_recaudos = db.query(Recaudo).filter(
        Recaudo.maquina_id == maquina_id
    ).first()
    
    if tiene_recaudos:
        # Si tiene recaudos, solo desactivar
        maquina.activa = False
        db.commit()
        
        # Registrar en auditoría
        auditoria_service = AuditoriaService(db)
        auditoria_service.registrar_accion(
            accion="eliminar_maquina",
            usuario_id=current_user.id,
            tabla_afectada="maquinas",
            registro_afectado_id=maquina.id,
            datos_anteriores={"activa": True},
            datos_nuevos={"activa": False},
            ip_address=request.client.host if request.client else None
        )
    else:
        # Si no tiene recaudos, se puede eliminar físicamente
        db.delete(maquina)
        db.commit()
        
        # Registrar en auditoría
        auditoria_service = AuditoriaService(db)
        auditoria_service.registrar_accion(
            accion="eliminar_maquina",
            usuario_id=current_user.id,
            tabla_afectada="maquinas",
            registro_afectado_id=maquina_id,
            datos_anteriores=maquina.to_dict(),
            ip_address=request.client.host if request.client else None
        )


@router.get("/{maquina_id}/estadisticas")
async def obtener_estadisticas_maquina(
    maquina_id: int,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtener estadísticas de una máquina.
    
    Args:
        maquina_id: ID de la máquina
        current_user: Usuario actual
        db: Sesión de base de datos
    
    Returns:
        Estadísticas de la máquina
    """
    from app.models.recaudo import Recaudo
    from sqlalchemy import func
    
    maquina = db.query(Maquina).filter(Maquina.id == maquina_id).first()
    
    if not maquina:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Máquina con ID {maquina_id} no encontrada"
        )
    
    # Calcular estadísticas
    recaudos = db.query(Recaudo).filter(Recaudo.maquina_id == maquina_id).all()
    
    if not recaudos:
        return {
            "maquina_id": maquina_id,
            "nombre": maquina.nombre,
            "total_recaudos": 0,
            "promedio_utilidad": 0,
            "utilidad_maxima": 0,
            "utilidad_minima": 0
        }
    
    utilidades = [r.utilidad_neta for r in recaudos]
    
    return {
        "maquina_id": maquina_id,
        "nombre": maquina.nombre,
        "total_recaudos": len(recaudos),
        "promedio_utilidad": round(sum(utilidades) / len(utilidades), 2),
        "utilidad_maxima": round(max(utilidades), 2),
        "utilidad_minima": round(min(utilidades), 2),
        "estado_ciclo": maquina.estado_ciclo,
        "numero_recaudos": maquina.numero_recaudos
    }