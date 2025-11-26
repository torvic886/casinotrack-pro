"""
===============================================
CASINOTRACK PRO - ROUTES: DASHBOARD
Endpoints de dashboard y estadísticas
===============================================
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, and_
from typing import List, Dict, Any
from datetime import date, datetime, timedelta

from app.database import get_db
from app.models.usuario import Usuario
from app.models.maquina import Maquina
from app.models.recaudo import Recaudo
from app.models.configuracion import Configuracion
from app.dependencies import get_current_user

# router = APIRouter(prefix="/dashboard", tags=["Dashboard"])
router = APIRouter(tags=["Dashboard"])


# ===============================================
# ENDPOINT: RESUMEN GENERAL
# ===============================================

@router.get("/resumen")
async def obtener_resumen_general(
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtener resumen general del sistema.
    
    Args:
        current_user: Usuario actual
        db: Sesión de base de datos
    
    Returns:
        Resumen con métricas principales
    """
    # Total de máquinas
    total_maquinas = db.query(Maquina).filter(Maquina.activa == True).count()
    maquinas_inactivas = db.query(Maquina).filter(Maquina.activa == False).count()
    
    # Total de recaudos
    total_recaudos = db.query(Recaudo).count()
    
    # Recaudos del mes actual
    inicio_mes = date.today().replace(day=1)
    recaudos_mes = db.query(Recaudo).filter(
        Recaudo.fecha_recaudo >= inicio_mes
    ).count()
    
    # Promedio de utilidad general
    promedio_utilidad = db.query(
        func.avg(Recaudo.utilidad_neta)
    ).scalar() or 0
    
    # Utilidad total del mes
    utilidad_mes = db.query(
        func.sum(Recaudo.utilidad_neta)
    ).filter(
        Recaudo.fecha_recaudo >= inicio_mes
    ).scalar() or 0
    
    # Máquinas que requieren reinicio
    maquinas_reinicio = db.query(Maquina).filter(
        and_(
            Maquina.activa == True,
            Maquina.numero_recaudos == 3
        )
    ).count()
    
    return {
        "maquinas": {
            "total": total_maquinas,
            "activas": total_maquinas,
            "inactivas": maquinas_inactivas,
            "requieren_reinicio": maquinas_reinicio
        },
        "recaudos": {
            "total_historico": total_recaudos,
            "mes_actual": recaudos_mes
        },
        "utilidad": {
            "promedio_general": round(promedio_utilidad, 2),
            "total_mes": round(utilidad_mes, 2)
        },
        "fecha_consulta": datetime.now().isoformat()
    }


# ===============================================
# ENDPOINT: TOP MÁQUINAS
# ===============================================

@router.get("/top-maquinas")
async def obtener_top_maquinas(
    limite: int = 10,
    periodo_dias: int = 90,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtener máquinas con mejor rendimiento.
    
    Args:
        limite: Cantidad de máquinas a retornar
        periodo_dias: Días a considerar
        current_user: Usuario actual
        db: Sesión de base de datos
    
    Returns:
        Lista de top máquinas
    """
    fecha_limite = date.today() - timedelta(days=periodo_dias)
    
    top_maquinas = db.query(
        Maquina.id,
        Maquina.nombre,
        func.count(Recaudo.id).label('total_recaudos'),
        func.avg(Recaudo.utilidad_neta).label('promedio_utilidad'),
        func.sum(Recaudo.utilidad_neta).label('utilidad_total')
    ).join(Recaudo).filter(
        and_(
            Maquina.activa == True,
            Recaudo.fecha_recaudo >= fecha_limite
        )
    ).group_by(Maquina.id, Maquina.nombre).order_by(
        desc('promedio_utilidad')
    ).limit(limite).all()
    
    return {
        "periodo_dias": periodo_dias,
        "top_maquinas": [
            {
                "id": m.id,
                "nombre": m.nombre,
                "total_recaudos": m.total_recaudos,
                "promedio_utilidad": round(m.promedio_utilidad, 2),
                "utilidad_total": round(m.utilidad_total, 2)
            }
            for m in top_maquinas
        ]
    }


# ===============================================
# ENDPOINT: GRÁFICO DE RECAUDOS
# ===============================================

@router.get("/grafico-recaudos")
async def obtener_grafico_recaudos(
    periodo_dias: int = 30,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtener datos para gráfico de recaudos por fecha.
    
    Args:
        periodo_dias: Días a considerar
        current_user: Usuario actual
        db: Sesión de base de datos
    
    Returns:
        Datos para gráfico
    """
    fecha_limite = date.today() - timedelta(days=periodo_dias)
    
    datos = db.query(
        Recaudo.fecha_recaudo,
        func.count(Recaudo.id).label('cantidad'),
        func.sum(Recaudo.utilidad_neta).label('utilidad_total')
    ).filter(
        Recaudo.fecha_recaudo >= fecha_limite
    ).group_by(Recaudo.fecha_recaudo).order_by(Recaudo.fecha_recaudo).all()
    
    return {
        "periodo_dias": periodo_dias,
        "datos": [
            {
                "fecha": d.fecha_recaudo.isoformat(),
                "cantidad_recaudos": d.cantidad,
                "utilidad_total": round(d.utilidad_total, 2)
            }
            for d in datos
        ]
    }


# ===============================================
# ENDPOINT: ESTADÍSTICAS POR MÁQUINA
# ===============================================

@router.get("/estadisticas-maquina/{maquina_id}")
async def obtener_estadisticas_maquina(
    maquina_id: int,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtener estadísticas detalladas de una máquina.
    
    Args:
        maquina_id: ID de la máquina
        current_user: Usuario actual
        db: Sesión de base de datos
    
    Returns:
        Estadísticas detalladas
    """
    maquina = db.query(Maquina).filter(Maquina.id == maquina_id).first()
    
    if not maquina:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Máquina con ID {maquina_id} no encontrada"
        )
    
    # Obtener recaudos
    recaudos = db.query(Recaudo).filter(
        Recaudo.maquina_id == maquina_id
    ).order_by(desc(Recaudo.fecha_recaudo)).all()
    
    if not recaudos:
        return {
            "maquina": {
                "id": maquina.id,
                "nombre": maquina.nombre,
                "estado": maquina.estado_ciclo
            },
            "estadisticas": {
                "total_recaudos": 0,
                "promedio_utilidad": 0,
                "utilidad_maxima": 0,
                "utilidad_minima": 0,
                "ultimo_recaudo": None
            }
        }
    
    utilidades = [r.utilidad_neta for r in recaudos]
    
    return {
        "maquina": {
            "id": maquina.id,
            "nombre": maquina.nombre,
            "estado": maquina.estado_ciclo,
            "numero_recaudos": maquina.numero_recaudos,
            "activa": maquina.activa
        },
        "estadisticas": {
            "total_recaudos": len(recaudos),
            "promedio_utilidad": round(sum(utilidades) / len(utilidades), 2),
            "utilidad_maxima": round(max(utilidades), 2),
            "utilidad_minima": round(min(utilidades), 2),
            "ultimo_recaudo": {
                "fecha": recaudos[0].fecha_recaudo.isoformat(),
                "utilidad": round(recaudos[0].utilidad_neta, 2)
            }
        },
        "ultimos_5_recaudos": [
            {
                "fecha": r.fecha_recaudo.isoformat(),
                "numero": r.numero_recaudo,
                "diferencia_incremental": r.diferencia_incremental,
                "utilidad_f": round(r.utilidad_f, 2),
                "utilidad_j": round(r.utilidad_j, 2)
            }
            for r in recaudos[:5]
        ]
    }


# ===============================================
# ENDPOINT: ALERTAS DEL SISTEMA
# ===============================================

@router.get("/alertas")
async def obtener_alertas(
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtener alertas del sistema.
    
    Args:
        current_user: Usuario actual
        db: Sesión de base de datos
    
    Returns:
        Lista de alertas
    """
    alertas = []
    
    # Máquinas que requieren reinicio
    maquinas_reinicio = db.query(Maquina).filter(
        and_(
            Maquina.activa == True,
            Maquina.numero_recaudos == 3
        )
    ).all()
    
    for maquina in maquinas_reinicio:
        alertas.append({
            "tipo": "reinicio_requerido",
            "severidad": "warning",
            "mensaje": f"La máquina '{maquina.nombre}' completó 3 recaudos y requiere reinicio de contadores",
            "maquina_id": maquina.id,
            "fecha": datetime.now().isoformat()
        })
    
    # Máquinas inactivas con recaudos recientes
    fecha_limite = date.today() - timedelta(days=30)
    maquinas_inactivas = db.query(Maquina).filter(Maquina.activa == False).all()
    
    for maquina in maquinas_inactivas:
        ultimo_recaudo = db.query(Recaudo).filter(
            Recaudo.maquina_id == maquina.id
        ).order_by(desc(Recaudo.fecha_recaudo)).first()
        
        if ultimo_recaudo and ultimo_recaudo.fecha_recaudo >= fecha_limite:
            alertas.append({
                "tipo": "maquina_inactiva",
                "severidad": "info",
                "mensaje": f"La máquina '{maquina.nombre}' está inactiva pero tiene recaudos recientes",
                "maquina_id": maquina.id,
                "fecha": datetime.now().isoformat()
            })
    
    return {
        "total_alertas": len(alertas),
        "alertas": alertas
    }


# ===============================================
# ENDPOINT: COMPARATIVA DE PERÍODOS
# ===============================================

@router.get("/comparativa-periodos")
async def obtener_comparativa_periodos(
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Comparar rendimiento del mes actual vs mes anterior.
    
    Args:
        current_user: Usuario actual
        db: Sesión de base de datos
    
    Returns:
        Comparativa de períodos
    """
    # Mes actual
    inicio_mes_actual = date.today().replace(day=1)
    
    # Mes anterior
    primer_dia_mes_anterior = (inicio_mes_actual - timedelta(days=1)).replace(day=1)
    ultimo_dia_mes_anterior = inicio_mes_actual - timedelta(days=1)
    
    # Recaudos mes actual
    recaudos_actual = db.query(Recaudo).filter(
        Recaudo.fecha_recaudo >= inicio_mes_actual
    ).all()
    
    # Recaudos mes anterior
    recaudos_anterior = db.query(Recaudo).filter(
        and_(
            Recaudo.fecha_recaudo >= primer_dia_mes_anterior,
            Recaudo.fecha_recaudo <= ultimo_dia_mes_anterior
        )
    ).all()
    
    # Calcular totales
    total_actual = sum(r.utilidad_neta for r in recaudos_actual) if recaudos_actual else 0
    total_anterior = sum(r.utilidad_neta for r in recaudos_anterior) if recaudos_anterior else 0
    
    # Calcular cambio porcentual
    if total_anterior > 0:
        cambio_porcentual = ((total_actual - total_anterior) / total_anterior) * 100
    else:
        cambio_porcentual = 0
    
    return {
        "mes_actual": {
            "total_recaudos": len(recaudos_actual),
            "utilidad_total": round(total_actual, 2),
            "promedio_por_recaudo": round(total_actual / len(recaudos_actual), 2) if recaudos_actual else 0
        },
        "mes_anterior": {
            "total_recaudos": len(recaudos_anterior),
            "utilidad_total": round(total_anterior, 2),
            "promedio_por_recaudo": round(total_anterior / len(recaudos_anterior), 2) if recaudos_anterior else 0
        },
        "comparativa": {
            "diferencia_absoluta": round(total_actual - total_anterior, 2),
            "cambio_porcentual": round(cambio_porcentual, 2),
            "tendencia": "creciente" if cambio_porcentual > 0 else "decreciente" if cambio_porcentual < 0 else "estable"
        }
    }