"""
===============================================
CASINOTRACK PRO - ROUTES: CHAT IA
Endpoints de chat con inteligencia artificial
===============================================
"""

from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Optional

from app.database import get_db
from app.models.usuario import Usuario
from app.services.gemini_service import GeminiService
from app.services.auditoria_service import AuditoriaService
from app.dependencies import get_current_user

# router = APIRouter(prefix="/chat-ia", tags=["Chat IA"])
router = APIRouter(tags=["Chat IA"])


# ===============================================
# SCHEMAS
# ===============================================

class ChatMensaje(BaseModel):
    """Schema para mensaje de chat"""
    mensaje: str = Field(..., min_length=1, max_length=1000, description="Mensaje del usuario")


class ChatRespuesta(BaseModel):
    """Schema para respuesta del chat"""
    respuesta: str
    pregunta: str
    timestamp: str
    error: bool = False


# ===============================================
# ENDPOINTS
# ===============================================

@router.post("/consultar", response_model=ChatRespuesta)
async def consultar_ia(
    request: Request,
    mensaje: ChatMensaje,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Consultar a la IA sobre datos del sistema.
    
    Args:
        request: Request de FastAPI
        mensaje: Mensaje del usuario
        current_user: Usuario actual
        db: Sesión de base de datos
    
    Returns:
        Respuesta de la IA
    """
    gemini_service = GeminiService(db)
    
    try:
        # Consultar a Gemini
        respuesta = await gemini_service.consultar_ia(mensaje.mensaje)
        
        # Registrar en auditoría
        auditoria_service = AuditoriaService(db)
        auditoria_service.registrar_accion(
            accion="consulta_ia",
            usuario_id=current_user.id,
            tabla_afectada="chat_ia",
            datos_nuevos={
                "pregunta": mensaje.mensaje,
                "respuesta_exitosa": not respuesta.get("error", False)
            },
            ip_address=request.client.host if request.client else None
        )
        
        return ChatRespuesta(**respuesta)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al procesar consulta: {str(e)}"
        )


@router.post("/analizar-maquina/{maquina_nombre}")
async def analizar_maquina(
    maquina_nombre: str,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Analizar rendimiento de una máquina específica con IA.
    
    Args:
        maquina_nombre: Nombre de la máquina
        current_user: Usuario actual
        db: Sesión de base de datos
    
    Returns:
        Análisis completo de la máquina
    """
    gemini_service = GeminiService(db)
    
    try:
        analisis = await gemini_service.analizar_maquina(maquina_nombre)
        return analisis
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al analizar máquina: {str(e)}"
        )


@router.get("/detectar-bajo-rendimiento")
async def detectar_bajo_rendimiento(
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Detectar máquinas con bajo rendimiento usando IA.
    
    Args:
        current_user: Usuario actual
        db: Sesión de base de datos
    
    Returns:
        Análisis de máquinas con bajo rendimiento
    """
    gemini_service = GeminiService(db)
    
    try:
        analisis = await gemini_service.detectar_bajo_rendimiento()
        return analisis
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al detectar bajo rendimiento: {str(e)}"
        )


@router.get("/analizar-tendencia")
async def analizar_tendencia(
    periodo_dias: int = 90,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Analizar tendencia general del sistema con IA.
    
    Args:
        periodo_dias: Días a analizar
        current_user: Usuario actual
        db: Sesión de base de datos
    
    Returns:
        Análisis de tendencia
    """
    if periodo_dias < 7:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El período debe ser de al menos 7 días"
        )
    
    if periodo_dias > 365:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El período no puede ser mayor a 365 días"
        )
    
    gemini_service = GeminiService(db)
    
    try:
        analisis = await gemini_service.analizar_tendencia(periodo_dias)
        return analisis
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al analizar tendencia: {str(e)}"
        )


@router.get("/contexto-sistema")
async def obtener_contexto_sistema(
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Obtener contexto completo del sistema para la IA.
    
    Args:
        current_user: Usuario actual
        db: Sesión de base de datos
    
    Returns:
        Contexto del sistema
    """
    gemini_service = GeminiService(db)
    
    try:
        contexto = gemini_service.obtener_contexto_sistema()
        return contexto
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al obtener contexto: {str(e)}"
        )


@router.get("/test-conexion")
async def test_conexion_gemini(
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Probar conexión con Gemini API.
    
    Args:
        current_user: Usuario actual
        db: Sesión de base de datos
    
    Returns:
        Estado de la conexión
    """
    gemini_service = GeminiService(db)
    
    if not gemini_service.model:
        return {
            "conectado": False,
            "mensaje": "Gemini API no está configurado. Verifica GEMINI_API_KEY en variables de entorno."
        }
    
    try:
        # Hacer consulta de prueba
        respuesta = await gemini_service.consultar_ia("Hola, ¿estás funcionando?")
        
        return {
            "conectado": not respuesta.get("error", False),
            "mensaje": "Conexión exitosa con Gemini API" if not respuesta.get("error") else "Error de conexión",
            "respuesta_prueba": respuesta.get("respuesta", "")[:100]
        }
        
    except Exception as e:
        return {
            "conectado": False,
            "mensaje": f"Error al conectar con Gemini: {str(e)}"
        }