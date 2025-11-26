"""
===============================================
CASINOTRACK PRO - SERVICE: GEMINI IA
Integración con Google Gemini API
===============================================
"""

from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import Optional, Dict, List, Any
from datetime import datetime, timedelta, date
import logging
import json

try:
    import google.generativeai as genai
except ImportError:
    genai = None
    logging.warning("google-generativeai no está instalado")

from app.models.maquina import Maquina
from app.models.recaudo import Recaudo
from config import settings

logger = logging.getLogger(__name__)


class GeminiService:
    """Servicio para interacción con Gemini IA"""
    
    def __init__(self, db: Session):
        self.db = db
        
        # Configurar Gemini API
        if genai and settings.GEMINI_API_KEY:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            self.model = genai.GenerativeModel(settings.GEMINI_MODEL)
        else:
            self.model = None
            logger.warning("Gemini API no está configurado")
    
    # ===============================================
    # OBTENER CONTEXTO DEL SISTEMA
    # ===============================================
    
    def obtener_contexto_sistema(self) -> Dict[str, Any]:
        """
        Obtener contexto completo del sistema para la IA.
        
        Returns:
            Diccionario con contexto del sistema
        """
        # Total de máquinas
        total_maquinas = self.db.query(Maquina).filter(Maquina.activa == True).count()
        
        # Total de recaudos
        total_recaudos = self.db.query(Recaudo).count()
        
        # Promedio de utilidad general
        promedio_utilidad = self.db.query(
            func.avg(Recaudo.utilidad_neta)
        ).scalar() or 0
        
        # Máquinas con mejor rendimiento (últimos 3 meses)
        fecha_limite = date.today() - timedelta(days=90)
        
        mejores_maquinas = self.db.query(
            Maquina.nombre,
            func.avg(Recaudo.utilidad_neta).label('promedio')
        ).join(Recaudo).filter(
            Recaudo.fecha_recaudo >= fecha_limite
        ).group_by(Maquina.id, Maquina.nombre).order_by(
            desc('promedio')
        ).limit(5).all()
        
        return {
            "total_maquinas": total_maquinas,
            "total_recaudos": total_recaudos,
            "promedio_utilidad_general": round(promedio_utilidad, 2),
            "mejores_maquinas": [
                {"nombre": m.nombre, "promedio": round(m.promedio, 2)}
                for m in mejores_maquinas
            ]
        }
    
    # ===============================================
    # OBTENER DATOS DE MÁQUINA
    # ===============================================
    
    def obtener_datos_maquina(self, maquina_nombre: str) -> Optional[Dict[str, Any]]:
        """
        Obtener datos completos de una máquina.
        
        Args:
            maquina_nombre: Nombre de la máquina
        
        Returns:
            Diccionario con datos de la máquina
        """
        maquina = self.db.query(Maquina).filter(
            Maquina.nombre.ilike(f"%{maquina_nombre}%")
        ).first()
        
        if not maquina:
            return None
        
        # Obtener últimos recaudos
        recaudos = self.db.query(Recaudo).filter(
            Recaudo.maquina_id == maquina.id
        ).order_by(desc(Recaudo.fecha_recaudo)).limit(10).all()
        
        # Calcular estadísticas
        utilidades = [r.utilidad_neta for r in recaudos]
        promedio = sum(utilidades) / len(utilidades) if utilidades else 0
        
        return {
            "id": maquina.id,
            "nombre": maquina.nombre,
            "estado_ciclo": maquina.estado_ciclo,
            "numero_recaudos": maquina.numero_recaudos,
            "activa": maquina.activa,
            "total_recaudos_historicos": len(recaudos),
            "promedio_utilidad": round(promedio, 2),
            "ultimos_recaudos": [
                {
                    "fecha": r.fecha_recaudo.isoformat(),
                    "numero": r.numero_recaudo,
                    "diferencia_incremental": r.diferencia_incremental,
                    "utilidad_neta": round(r.utilidad_neta, 2)
                }
                for r in recaudos[:5]
            ]
        }
    
    # ===============================================
    # GENERAR PROMPT CON CONTEXTO
    # ===============================================
    
    def generar_prompt_con_contexto(self, pregunta_usuario: str) -> str:
        """
        Generar prompt con contexto del sistema.
        
        Args:
            pregunta_usuario: Pregunta del usuario
        
        Returns:
            Prompt completo
        """
        contexto = self.obtener_contexto_sistema()
        
        prompt = f"""
Eres un asistente experto en análisis de datos de un sistema de control de recaudo para casinos llamado CasinoTrack Pro.

CONTEXTO DEL SISTEMA:
- Total de máquinas activas: {contexto['total_maquinas']}
- Total de recaudos registrados: {contexto['total_recaudos']}
- Promedio de utilidad general: ${contexto['promedio_utilidad_general']:,.2f}

MEJORES MÁQUINAS (últimos 3 meses):
{chr(10).join([f"- {m['nombre']}: ${m['promedio']:,.2f}" for m in contexto['mejores_maquinas']])}

REGLAS DE NEGOCIO:
1. Los recaudos se hacen cada 15 días (domingos)
2. Cada máquina tiene un ciclo de 3 recaudos antes de reiniciar contadores
3. Utilidad se calcula: (Diferencia_Incremental × 10) - GastoEnergia
4. Diferencia incremental:
   - Recaudo 1: Diferencia directa (In - Out)
   - Recaudo 2: Diferencia_R2 - Diferencia_R1
   - Recaudo 3: Diferencia_R3 - Diferencia_R2

PREGUNTA DEL USUARIO:
{pregunta_usuario}

Responde de manera clara, concisa y profesional. Si necesitas más datos específicos, menciona qué información adicional sería útil.
"""
        return prompt
    
    # ===============================================
    # CONSULTAR IA
    # ===============================================
    
    async def consultar_ia(self, pregunta: str) -> Dict[str, Any]:
        """
        Consultar a Gemini IA.
        
        Args:
            pregunta: Pregunta del usuario
        
        Returns:
            Respuesta de la IA
        """
        if not self.model:
            return {
                "respuesta": "Lo siento, el servicio de IA no está disponible en este momento. Por favor verifica que GEMINI_API_KEY esté configurado.",
                "error": True
            }
        
        try:
            # Generar prompt con contexto
            prompt = self.generar_prompt_con_contexto(pregunta)
            
            # Consultar a Gemini
            response = self.model.generate_content(prompt)
            
            return {
                "respuesta": response.text,
                "pregunta": pregunta,
                "timestamp": datetime.now().isoformat(),
                "error": False
            }
            
        except Exception as e:
            logger.error(f"Error al consultar Gemini: {str(e)}")
            return {
                "respuesta": f"Error al procesar la consulta: {str(e)}",
                "error": True
            }
    
    # ===============================================
    # ANÁLISIS ESPECÍFICOS
    # ===============================================
    
    async def analizar_maquina(self, maquina_nombre: str) -> Dict[str, Any]:
        """
        Análisis completo de una máquina específica.
        
        Args:
            maquina_nombre: Nombre de la máquina
        
        Returns:
            Análisis completo
        """
        datos = self.obtener_datos_maquina(maquina_nombre)
        
        if not datos:
            return {
                "respuesta": f"No se encontró la máquina '{maquina_nombre}'",
                "error": True
            }
        
        pregunta = f"""
Analiza el rendimiento de la máquina '{maquina_nombre}' con los siguientes datos:

DATOS DE LA MÁQUINA:
{json.dumps(datos, indent=2, ensure_ascii=False)}

Proporciona:
1. Análisis del rendimiento actual
2. Tendencia observada
3. Comparación con el promedio general
4. Recomendaciones para mejorar o mantener el rendimiento
"""
        
        return await self.consultar_ia(pregunta)
    
    async def detectar_bajo_rendimiento(self) -> Dict[str, Any]:
        """
        Detectar máquinas con bajo rendimiento.
        
        Returns:
            Análisis de máquinas con bajo rendimiento
        """
        # Obtener promedio general
        promedio_general = self.db.query(
            func.avg(Recaudo.utilidad_neta)
        ).scalar() or 0
        
        # Calcular umbral
        umbral = promedio_general * (1 - settings.UMBRAL_BAJO_RENDIMIENTO)
        
        # Obtener máquinas bajo el umbral
        fecha_limite = date.today() - timedelta(days=30)
        
        maquinas_bajo_rendimiento = self.db.query(
            Maquina.nombre,
            func.avg(Recaudo.utilidad_neta).label('promedio')
        ).join(Recaudo).filter(
            Recaudo.fecha_recaudo >= fecha_limite
        ).group_by(Maquina.id, Maquina.nombre).having(
            func.avg(Recaudo.utilidad_neta) < umbral
        ).all()
        
        if not maquinas_bajo_rendimiento:
            return {
                "respuesta": "✅ No se detectaron máquinas con bajo rendimiento significativo.",
                "error": False
            }
        
        pregunta = f"""
Se han detectado {len(maquinas_bajo_rendimiento)} máquinas con rendimiento por debajo del umbral.

PROMEDIO GENERAL: ${promedio_general:,.2f}
UMBRAL DE ALERTA: ${umbral:,.2f} ({settings.UMBRAL_BAJO_RENDIMIENTO*100}% por debajo)

MÁQUINAS CON BAJO RENDIMIENTO:
{chr(10).join([f"- {m.nombre}: ${m.promedio:,.2f}" for m in maquinas_bajo_rendimiento])}

Proporciona:
1. Análisis de por qué estas máquinas podrían tener bajo rendimiento
2. Recomendaciones específicas para cada caso
3. Acciones correctivas sugeridas
"""
        
        return await self.consultar_ia(pregunta)
    
    async def analizar_tendencia(self, periodo_dias: int = 90) -> Dict[str, Any]:
        """
        Analizar tendencia general del sistema.
        
        Args:
            periodo_dias: Días a analizar
        
        Returns:
            Análisis de tendencia
        """
        fecha_limite = date.today() - timedelta(days=periodo_dias)
        
        # Obtener recaudos del período
        recaudos_periodo = self.db.query(
            Recaudo.fecha_recaudo,
            func.sum(Recaudo.utilidad_neta).label('total_dia')
        ).filter(
            Recaudo.fecha_recaudo >= fecha_limite
        ).group_by(Recaudo.fecha_recaudo).order_by(Recaudo.fecha_recaudo).all()
        
        if not recaudos_periodo:
            return {
                "respuesta": "No hay datos suficientes para analizar tendencia.",
                "error": True
            }
        
        datos_tendencia = [
            {
                "fecha": r.fecha_recaudo.isoformat(),
                "total": round(r.total_dia, 2)
            }
            for r in recaudos_periodo
        ]
        
        pregunta = f"""
Analiza la tendencia de recaudos de los últimos {periodo_dias} días:

DATOS:
{json.dumps(datos_tendencia, indent=2, ensure_ascii=False)}

Proporciona:
1. Identificación de la tendencia (creciente, decreciente, estable)
2. Patrones observados (días de mayor/menor recaudo)
3. Proyección para el próximo mes
4. Recomendaciones estratégicas
"""
        
        return await self.consultar_ia(pregunta)