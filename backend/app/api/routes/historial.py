"""
===============================================
CASINOTRACK PRO - ROUTES: HISTORIAL
Endpoints de historial de contadores
===============================================
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import List, Optional
from datetime import date

from app.database import get_db
from app.models.usuario import Usuario
from app.models.maquina import Maquina
from app.models.historial import HistorialContador
from app.dependencies import get_current_user

# router = APIRouter(prefix="/historial", tags=["Historial"])
router = APIRouter(tags=["Historial"])

# ===============================================
# ENDPOINT: LISTAR HISTORIALES
# ===============================================

@router.get("/")
async def listar_historiales(
    skip: int = 0,
    limit: int = 100,
    maquina_id: Optional[int] = None,
    fecha_desde: Optional[date] = None,
    fecha_hasta: Optional[date] = None,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Listar historiales de contadores con filtros.
    
    Args:
        skip: Registros a saltar
        limit: Límite de registros
        maquina_id: Filtrar por máquina
        fecha_desde: Fecha desde
        fecha_hasta: Fecha hasta
        current_user: Usuario actual
        db: Sesión de base de datos
    
    Returns:
        Lista de historiales
    """
    query = db.query(HistorialContador)
    
    if maquina_id:
        query = query.filter(HistorialContador.maquina_id == maquina_id)
    
    if fecha_desde:
        query = query.filter(HistorialContador.fecha_snapshot >= fecha_desde)
    
    if fecha_hasta:
        query = query.filter(HistorialContador.fecha_snapshot <= fecha_hasta)
    
    historiales = query.order_by(
        desc(HistorialContador.fecha_snapshot)
    ).offset(skip).limit(limit).all()
    
    return {
        "total": query.count(),
        "historiales": [
            {
                "id": h.id,
                "maquina_id": h.maquina_id,
                "maquina_nombre": h.maquina.nombre if h.maquina else None,
                "fecha_snapshot": h.fecha_snapshot.isoformat(),
                "contador_in_final": h.contador_in_final,
                "contador_out_final": h.contador_out_final,
                "diferencia_final": h.diferencia_final,
                "recaudo1": h.recaudo1_data,
                "recaudo2": h.recaudo2_data,
                "recaudo3": h.recaudo3_data,
                "utilidad_total_ciclo": round(h.utilidad_total_ciclo, 2)
            }
            for h in historiales
        ]
    }


# ===============================================
# ENDPOINT: OBTENER HISTORIAL POR ID
# ===============================================

@router.get("/{historial_id}")
async def obtener_historial(
    historial_id: int,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtener un historial por ID.
    
    Args:
        historial_id: ID del historial
        current_user: Usuario actual
        db: Sesión de base de datos
    
    Returns:
        Historial completo
    """
    historial = db.query(HistorialContador).filter(
        HistorialContador.id == historial_id
    ).first()
    
    if not historial:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Historial con ID {historial_id} no encontrado"
        )
    
    return {
        "id": historial.id,
        "maquina_id": historial.maquina_id,
        "maquina_nombre": historial.maquina.nombre if historial.maquina else None,
        "fecha_snapshot": historial.fecha_snapshot.isoformat(),
        "contador_in_final": historial.contador_in_final,
        "contador_out_final": historial.contador_out_final,
        "diferencia_final": historial.diferencia_final,
        "recaudo1": historial.recaudo1_data,
        "recaudo2": historial.recaudo2_data,
        "recaudo3": historial.recaudo3_data,
        "utilidad_total_ciclo": round(historial.utilidad_total_ciclo, 2),
        "fecha_guardado": historial.fecha_guardado.isoformat()
    }


# ===============================================
# ENDPOINT: HISTORIAL POR MÁQUINA
# ===============================================

@router.get("/maquina/{maquina_id}")
async def obtener_historial_maquina(
    maquina_id: int,
    limit: int = 10,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtener historial completo de una máquina.
    
    Args:
        maquina_id: ID de la máquina
        limit: Límite de registros
        current_user: Usuario actual
        db: Sesión de base de datos
    
    Returns:
        Historial de la máquina
    """
    maquina = db.query(Maquina).filter(Maquina.id == maquina_id).first()
    
    if not maquina:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Máquina con ID {maquina_id} no encontrada"
        )
    
    historiales = db.query(HistorialContador).filter(
        HistorialContador.maquina_id == maquina_id
    ).order_by(desc(HistorialContador.fecha_snapshot)).limit(limit).all()
    
    return {
        "maquina": {
            "id": maquina.id,
            "nombre": maquina.nombre,
            "estado_actual": maquina.estado_ciclo
        },
        "total_ciclos_completados": len(historiales),
        "historiales": [
            {
                "id": h.id,
                "fecha_ciclo": h.fecha_snapshot.isoformat(),
                "contador_in_final": h.contador_in_final,
                "contador_out_final": h.contador_out_final,
                "utilidad_total_ciclo": round(h.utilidad_total_ciclo, 2)
            }
            for h in historiales
        ]
    }


# ===============================================
# ENDPOINT: ESTADÍSTICAS DE CICLOS
# ===============================================

@router.get("/estadisticas/ciclos")
async def obtener_estadisticas_ciclos(
    maquina_id: Optional[int] = None,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtener estadísticas de ciclos completados.
    
    Args:
        maquina_id: Filtrar por máquina (opcional)
        current_user: Usuario actual
        db: Sesión de base de datos
    
    Returns:
        Estadísticas de ciclos
    """
    query = db.query(HistorialContador)
    
    if maquina_id:
        query = query.filter(HistorialContador.maquina_id == maquina_id)
    
    historiales = query.all()
    
    if not historiales:
        return {
            "total_ciclos": 0,
            "utilidad_promedio_por_ciclo": 0,
            "utilidad_total": 0,
            "ciclo_mejor": None,
            "ciclo_peor": None
        }
    
    utilidades = [h.utilidad_total_ciclo for h in historiales]
    mejor_ciclo = max(historiales, key=lambda h: h.utilidad_total_ciclo)
    peor_ciclo = min(historiales, key=lambda h: h.utilidad_total_ciclo)
    
    return {
        "total_ciclos": len(historiales),
        "utilidad_promedio_por_ciclo": round(sum(utilidades) / len(utilidades), 2),
        "utilidad_total": round(sum(utilidades), 2),
        "ciclo_mejor": {
            "maquina": mejor_ciclo.maquina.nombre,
            "fecha": mejor_ciclo.fecha_snapshot.isoformat(),
            "utilidad": round(mejor_ciclo.utilidad_total_ciclo, 2)
        },
        "ciclo_peor": {
            "maquina": peor_ciclo.maquina.nombre,
            "fecha": peor_ciclo.fecha_snapshot.isoformat(),
            "utilidad": round(peor_ciclo.utilidad_total_ciclo, 2)
        }
    }


# ===============================================
# ENDPOINT: COMPARAR CICLOS
# ===============================================

@router.get("/comparar/{historial_id1}/{historial_id2}")
async def comparar_ciclos(
    historial_id1: int,
    historial_id2: int,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Comparar dos ciclos de historial.
    
    Args:
        historial_id1: ID del primer historial
        historial_id2: ID del segundo historial
        current_user: Usuario actual
        db: Sesión de base de datos
    
    Returns:
        Comparativa entre ciclos
    """
    historial1 = db.query(HistorialContador).filter(
        HistorialContador.id == historial_id1
    ).first()
    
    historial2 = db.query(HistorialContador).filter(
        HistorialContador.id == historial_id2
    ).first()
    
    if not historial1:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Historial con ID {historial_id1} no encontrado"
        )
    
    if not historial2:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Historial con ID {historial_id2} no encontrado"
        )
    
    diferencia_utilidad = historial1.utilidad_total_ciclo - historial2.utilidad_total_ciclo
    porcentaje_cambio = (diferencia_utilidad / historial2.utilidad_total_ciclo) * 100 if historial2.utilidad_total_ciclo != 0 else 0
    
    return {
        "ciclo1": {
            "id": historial1.id,
            "maquina": historial1.maquina.nombre,
            "fecha": historial1.fecha_snapshot.isoformat(),
            "utilidad_total": round(historial1.utilidad_total_ciclo, 2)
        },
        "ciclo2": {
            "id": historial2.id,
            "maquina": historial2.maquina.nombre,
            "fecha": historial2.fecha_snapshot.isoformat(),
            "utilidad_total": round(historial2.utilidad_total_ciclo, 2)
        },
        "comparativa": {
            "diferencia_absoluta": round(diferencia_utilidad, 2),
            "porcentaje_cambio": round(porcentaje_cambio, 2),
            "mejor_ciclo": "ciclo1" if historial1.utilidad_total_ciclo > historial2.utilidad_total_ciclo else "ciclo2"
        }
    }