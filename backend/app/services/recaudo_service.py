"""
===============================================
CASINOTRACK PRO - SERVICE: RECAUDO
Lógica de negocio para recaudos
===============================================
"""

from sqlalchemy.orm import Session
from sqlalchemy import and_, desc
from typing import Optional, Dict, List
from datetime import date, datetime
import logging

from app.models.maquina import Maquina
from app.models.recaudo import Recaudo
from app.models.configuracion import Configuracion
from app.models.historial import HistorialContador
from app.schemas.recaudo import RecaudoCreate, RecaudoCalculo
from app.core.email import send_alerta_reinicio_contadores
from config import settings

logger = logging.getLogger(__name__)


class RecaudoService:
    """Servicio para gestión de recaudos"""
    
    def __init__(self, db: Session):
        self.db = db
    
    # ===============================================
    # OBTENER CONFIGURACIONES VIGENTES
    # ===============================================
    
    def obtener_configuracion_vigente(self, nombre: str, anio: int) -> float:
        """
        Obtener valor de configuración vigente.
        
        Args:
            nombre: Nombre de la configuración
            anio: Año de vigencia
        
        Returns:
            Valor de la configuración
        """
        config = self.db.query(Configuracion).filter(
            and_(
                Configuracion.nombre == nombre,
                Configuracion.anio_vigencia == anio
            )
        ).first()
        
        if not config:
            raise ValueError(f"No existe configuración '{nombre}' para el año {anio}")
        
        return config.valor
    
    # ===============================================
    # OBTENER RECAUDO ANTERIOR
    # ===============================================
    
    def obtener_recaudo_anterior(self, maquina_id: int) -> Optional[Recaudo]:
        """
        Obtener el último recaudo de una máquina.
        
        Args:
            maquina_id: ID de la máquina
        
        Returns:
            Último recaudo o None
        """
        return self.db.query(Recaudo).filter(
            Recaudo.maquina_id == maquina_id
        ).order_by(desc(Recaudo.fecha_recaudo)).first()
    
    # ===============================================
    # VALIDAR RECAUDO
    # ===============================================
    
    def validar_recaudo(
        self,
        maquina: Maquina,
        fecha_recaudo: date,
        contador_in: int,
        contador_out: int
    ) -> Dict[str, any]:
        """
        Validar datos de un recaudo antes de registrar.
        
        Args:
            maquina: Máquina a recaudar
            fecha_recaudo: Fecha del recaudo
            contador_in: Contador In actual
            contador_out: Contador Out actual
        
        Returns:
            Diccionario con resultado de validación
        """
        errores = []
        alertas = []
        
        # Validar que la máquina esté activa
        if not maquina.activa:
            errores.append("La máquina está desactivada")
        
        # Validar que no requiera reinicio
        if maquina.requiere_reinicio:
            errores.append("La máquina requiere reinicio de contadores (ya completó 3 recaudos)")
        
        # Validar que In sea mayor que Out
        if contador_in <= contador_out:
            errores.append(f"El contador In ({contador_in}) debe ser mayor que Out ({contador_out})")
        
        # Validar que los contadores sean mayores o iguales a los actuales
        if contador_in < maquina.contador_in:
            errores.append(f"El nuevo contador In ({contador_in}) no puede ser menor al actual ({maquina.contador_in})")
        
        if contador_out < maquina.contador_out:
            errores.append(f"El nuevo contador Out ({contador_out}) no puede ser menor al actual ({maquina.contador_out})")
        
        # Validar fecha
        if fecha_recaudo > date.today():
            errores.append("La fecha del recaudo no puede ser futura")
        
        # Validar que sea domingo (alerta, no error)
        if fecha_recaudo.weekday() != 6:  # 6 = Domingo
            alertas.append("⚠️ La fecha seleccionada no es domingo. Los recaudos normalmente se hacen en domingo.")
        
        # Validar duplicados
        recaudo_existente = self.db.query(Recaudo).filter(
            and_(
                Recaudo.maquina_id == maquina.id,
                Recaudo.fecha_recaudo == fecha_recaudo
            )
        ).first()
        
        if recaudo_existente:
            errores.append(f"Ya existe un recaudo para esta máquina en la fecha {fecha_recaudo}")
        
        # Validar diferencia incremental anómala
        diferencia_actual = contador_in - contador_out
        recaudo_anterior = self.obtener_recaudo_anterior(maquina.id)
        
        if recaudo_anterior:
            diferencia_incremental = diferencia_actual - recaudo_anterior.diferencia_actual
            
            # Alertar si la diferencia incremental es negativa
            if diferencia_incremental < 0:
                alertas.append(f"⚠️ La diferencia incremental es negativa ({diferencia_incremental}). Verifica los contadores.")
            
            # Alertar si es muy baja (< 10% del promedio)
            if diferencia_incremental < (recaudo_anterior.diferencia_incremental * 0.1):
                alertas.append(f"⚠️ La diferencia incremental es muy baja comparada con el recaudo anterior.")
            
            # Alertar si es muy alta (> 300% del promedio)
            if diferencia_incremental > (recaudo_anterior.diferencia_incremental * 3):
                alertas.append(f"⚠️ La diferencia incremental es muy alta comparada con el recaudo anterior.")
        
        return {
            "valido": len(errores) == 0,
            "errores": errores,
            "alertas": alertas
        }
    
    # ===============================================
    # CALCULAR RECAUDO
    # ===============================================
    
    def calcular_recaudo(
        self,
        maquina: Maquina,
        fecha_recaudo: date,
        contador_in_actual: int,
        contador_out_actual: int,
        aplica_gasto_energia: bool = True
    ) -> RecaudoCalculo:
        """
        Calcular todos los valores de un recaudo.
        
        Args:
            maquina: Máquina
            fecha_recaudo: Fecha del recaudo
            contador_in_actual: Contador In actual
            contador_out_actual: Contador Out actual
            aplica_gasto_energia: Si aplica GastoEnergia (False para Tabla 2)
        
        Returns:
            RecaudoCalculo con todos los valores calculados
        """
        # Obtener número de recaudo
        numero_recaudo = maquina.proximo_recaudo
        
        # Obtener recaudo anterior
        recaudo_anterior = self.obtener_recaudo_anterior(maquina.id)
        
        # Contadores anteriores
        if recaudo_anterior and numero_recaudo > 1:
            contador_in_anterior = recaudo_anterior.contador_in_actual
            contador_out_anterior = recaudo_anterior.contador_out_actual
            diferencia_anterior = recaudo_anterior.diferencia_actual
        else:
            contador_in_anterior = 0
            contador_out_anterior = 0
            diferencia_anterior = 0
        
        # Diferencia actual
        diferencia_actual = contador_in_actual - contador_out_actual
        
        # Diferencia incremental
        diferencia_incremental = Recaudo.calcular_diferencia_incremental(
            numero_recaudo,
            diferencia_actual,
            diferencia_anterior
        )
        
        # Obtener GastoEnergia vigente
        anio = fecha_recaudo.year
        gasto_energia = 0.0
        
        if aplica_gasto_energia:
            try:
                gasto_energia = self.obtener_configuracion_vigente("GastoEnergia", anio)
            except ValueError:
                logger.warning(f"No se encontró GastoEnergia para el año {anio}, usando 0")
        
        # Calcular utilidades
        utilidades = Recaudo.calcular_utilidades(
            diferencia_incremental,
            gasto_energia,
            aplica_gasto_energia
        )
        
        # Generar alertas si hay valores anómalos
        alerta = None
        if diferencia_incremental < 0:
            alerta = "⚠️ Diferencia incremental negativa"
        elif recaudo_anterior and diferencia_incremental < (recaudo_anterior.diferencia_incremental * 0.1):
            alerta = "⚠️ Diferencia incremental muy baja"
        elif recaudo_anterior and diferencia_incremental > (recaudo_anterior.diferencia_incremental * 3):
            alerta = "⚠️ Diferencia incremental muy alta"
        
        return RecaudoCalculo(
            maquina_id=maquina.id,
            maquina_nombre=maquina.nombre,
            numero_recaudo=numero_recaudo,
            contador_in_anterior=contador_in_anterior,
            contador_out_anterior=contador_out_anterior,
            diferencia_anterior=diferencia_anterior,
            contador_in_actual=contador_in_actual,
            contador_out_actual=contador_out_actual,
            diferencia_actual=diferencia_actual,
            diferencia_incremental=diferencia_incremental,
            utilidad_bruta=utilidades["utilidad_bruta"],
            gasto_energia_aplicado=utilidades["gasto_energia_aplicado"],
            utilidad_neta=utilidades["utilidad_neta"],
            utilidad_f=utilidades["utilidad_f"],
            utilidad_j=utilidades["utilidad_j"],
            alerta=alerta
        )
    
    # ===============================================
    # REGISTRAR RECAUDO
    # ===============================================
    
    async def registrar_recaudo(
        self,
        data: RecaudoCreate,
        usuario_id: int,
        aplica_gasto_energia: bool = True
    ) -> Recaudo:
        """
        Registrar un nuevo recaudo.
        
        Args:
            data: Datos del recaudo
            usuario_id: ID del usuario que registra
            aplica_gasto_energia: Si aplica GastoEnergia
        
        Returns:
            Recaudo registrado
        """
        # Obtener máquina
        maquina = self.db.query(Maquina).filter(Maquina.id == data.maquina_id).first()
        
        if not maquina:
            raise ValueError(f"No existe máquina con ID {data.maquina_id}")
        
        # Validar recaudo
        validacion = self.validar_recaudo(
            maquina,
            data.fecha_recaudo,
            data.contador_in_actual,
            data.contador_out_actual
        )
        
        if not validacion["valido"]:
            raise ValueError(f"Errores de validación: {', '.join(validacion['errores'])}")
        
        # Calcular recaudo
        calculo = self.calcular_recaudo(
            maquina,
            data.fecha_recaudo,
            data.contador_in_actual,
            data.contador_out_actual,
            aplica_gasto_energia
        )
        
        # Crear recaudo
        nuevo_recaudo = Recaudo(
            maquina_id=maquina.id,
            fecha_recaudo=data.fecha_recaudo,
            numero_recaudo=calculo.numero_recaudo,
            contador_in_anterior=calculo.contador_in_anterior,
            contador_out_anterior=calculo.contador_out_anterior,
            diferencia_anterior=calculo.diferencia_anterior,
            contador_in_actual=calculo.contador_in_actual,
            contador_out_actual=calculo.contador_out_actual,
            diferencia_actual=calculo.diferencia_actual,
            diferencia_incremental=calculo.diferencia_incremental,
            utilidad_bruta=calculo.utilidad_bruta,
            gasto_energia_aplicado=calculo.gasto_energia_aplicado,
            utilidad_neta=calculo.utilidad_neta,
            utilidad_f=calculo.utilidad_f,
            utilidad_j=calculo.utilidad_j,
            usuario_id=usuario_id
        )
        
        self.db.add(nuevo_recaudo)
        
        # Actualizar máquina
        maquina.actualizar_contadores(
            calculo.contador_in_actual,
            calculo.contador_out_actual
        )
        maquina.incrementar_recaudo()
        
        # Verificar si debe reiniciar
        if maquina.requiere_reinicio:
            await self.reiniciar_contadores(maquina)
        
        self.db.commit()
        self.db.refresh(nuevo_recaudo)
        
        logger.info(f"Recaudo registrado: Máquina {maquina.nombre}, Recaudo #{calculo.numero_recaudo}")
        
        return nuevo_recaudo
    
    # ===============================================
    # REINICIAR CONTADORES
    # ===============================================
    
    async def reiniciar_contadores(self, maquina: Maquina) -> None:
        """
        Reiniciar contadores de una máquina después del Recaudo 3.
        
        Args:
            maquina: Máquina a reiniciar
        """
        logger.info(f"Reiniciando contadores de máquina: {maquina.nombre}")
        
        # Obtener los 3 recaudos
        recaudos = self.db.query(Recaudo).filter(
            Recaudo.maquina_id == maquina.id
        ).order_by(desc(Recaudo.fecha_recaudo)).limit(3).all()
        
        if len(recaudos) < 3:
            logger.warning(f"No hay 3 recaudos para guardar historial de {maquina.nombre}")
            return
        
        # Ordenar recaudos (más antiguo primero)
        recaudos.reverse()
        
        # Crear historial
        historial_data = HistorialContador.crear_desde_recaudos(
            maquina.id,
            recaudos[0].to_dict(),
            recaudos[1].to_dict(),
            recaudos[2].to_dict()
        )
        
        historial = HistorialContador(**historial_data)
        self.db.add(historial)
        
        # Reiniciar máquina
        maquina.reiniciar_contadores()
        
        # Enviar email de alerta
        if settings.ADMIN_EMAIL:
            try:
                await send_alerta_reinicio_contadores(
                    maquina.nombre,
                    settings.ADMIN_EMAIL
                )
            except Exception as e:
                logger.error(f"Error al enviar email de reinicio: {str(e)}")
        
        logger.info(f"✅ Contadores reiniciados exitosamente: {maquina.nombre}")