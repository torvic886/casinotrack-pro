"""
===============================================
CASINOTRACK PRO - SERVICE: REPORTE
Lógica de negocio para generación de reportes
===============================================
"""

from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List, Dict
from datetime import date, datetime
import logging

from app.models.recaudo import Recaudo
from app.models.usuario import Usuario
from app.models.maquina import Maquina
from app.models.configuracion import Configuracion
from app.models.reporte import ReporteGuardado
from app.schemas.reporte import ReporteGenerar, ReportePreview, ReporteMaquina

logger = logging.getLogger(__name__)


class ReporteService:
    """Servicio para generación de reportes"""
    
    def __init__(self, db: Session):
        self.db = db
    
    # ===============================================
    # OBTENER CONFIGURACIÓN VIGENTE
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
    # OBTENER RECAUDOS DE UNA FECHA
    # ===============================================
    
    def obtener_recaudos_fecha(self, fecha: date) -> List[Recaudo]:
        """
        Obtener todos los recaudos de una fecha específica.
        
        Args:
            fecha: Fecha del recaudo
        
        Returns:
            Lista de recaudos
        """
        recaudos = self.db.query(Recaudo).filter(
            Recaudo.fecha_recaudo == fecha
        ).all()
        
        if not recaudos:
            raise ValueError(f"No existen recaudos para la fecha {fecha}")
        
        return recaudos
    
    # ===============================================
    # VALIDAR SELECCIÓN DE MÁQUINAS
    # ===============================================
    
    def validar_seleccion_maquinas(
        self,
        recaudos: List[Recaudo],
        maquinas_tabla2_ids: List[int]
    ) -> Dict[str, any]:
        """
        Validar que las máquinas seleccionadas sean válidas.
        
        Args:
            recaudos: Lista de recaudos de la fecha
            maquinas_tabla2_ids: IDs de máquinas para Tabla 2
        
        Returns:
            Diccionario con resultado de validación
        """
        errores = []
        
        # Validar que sean exactamente 2 máquinas
        if len(maquinas_tabla2_ids) != 2:
            errores.append("Debe seleccionar exactamente 2 máquinas para Tabla 2")
        
        # Validar que sean diferentes
        if len(set(maquinas_tabla2_ids)) != 2:
            errores.append("Las 2 máquinas deben ser diferentes")
        
        # Validar que existan en los recaudos
        maquinas_disponibles = [r.maquina_id for r in recaudos]
        
        for maquina_id in maquinas_tabla2_ids:
            if maquina_id not in maquinas_disponibles:
                errores.append(f"La máquina ID {maquina_id} no tiene recaudo en esta fecha")
        
        # Validar que queden al menos 1 máquina para Tabla 1
        if len(recaudos) - 2 < 1:
            errores.append("Debe haber al menos 1 máquina en Tabla 1")
        
        return {
            "valido": len(errores) == 0,
            "errores": errores
        }
    
    # ===============================================
    # GENERAR PREVIEW DE REPORTE
    # ===============================================
    
    def generar_preview(self, data: ReporteGenerar) -> ReportePreview:
        """
        Generar vista previa del reporte antes de guardarlo.
        
        Args:
            data: Datos para generar el reporte
        
        Returns:
            Preview del reporte
        """
        # Obtener recaudos de la fecha
        recaudos = self.obtener_recaudos_fecha(data.fecha_recaudo)
        
        # Validar selección
        validacion = self.validar_seleccion_maquinas(recaudos, data.maquinas_tabla2_ids)
        
        if not validacion["valido"]:
            raise ValueError(f"Errores de validación: {', '.join(validacion['errores'])}")
        
        # Obtener configuraciones vigentes
        anio = data.fecha_recaudo.year
        gasto_energia = self.obtener_configuracion_vigente("GastoEnergia", anio)
        gasto_transporte = self.obtener_configuracion_vigente("GastoTransporte", anio)
        
        # Separar máquinas en Tabla 1 y Tabla 2
        maquinas_tabla1 = []
        maquinas_tabla2 = []
        
        for recaudo in recaudos:
            maquina_data = ReporteMaquina(
                id=recaudo.maquina_id,
                nombre=recaudo.maquina.nombre,
                utilidad_f=recaudo.utilidad_f
            )
            
            if recaudo.maquina_id in data.maquinas_tabla2_ids:
                maquinas_tabla2.append(maquina_data)
            else:
                maquinas_tabla1.append(maquina_data)
        
        # Calcular totales
        totales = ReporteGuardado.calcular_totales(
            [m.dict() for m in maquinas_tabla1],
            [m.dict() for m in maquinas_tabla2],
            gasto_transporte
        )
        
        # Calcular total de GastoEnergia aplicado
        gasto_energia_total = gasto_energia * len(maquinas_tabla1)
        
        # Obtener número de recaudo (todos los recaudos de la fecha tienen el mismo número)
        numero_recaudo = recaudos[0].numero_recaudo
        
        return ReportePreview(
            fecha_recaudo=data.fecha_recaudo,
            numero_recaudo=numero_recaudo,
            maquinas_tabla1=maquinas_tabla1,
            subtotal_tabla1=totales["subtotal_tabla1"],
            gasto_energia_total_aplicado=gasto_energia_total,
            gasto_transporte_aplicado=gasto_transporte,
            total_tabla1=totales["total_tabla1"],
            maquinas_tabla2=maquinas_tabla2,
            total_tabla2=totales["total_tabla2"],
            total_general=totales["total_general"],
            gasto_energia_vigente=gasto_energia,
            gasto_transporte_vigente=gasto_transporte
        )
    
    # ===============================================
    # GENERAR Y GUARDAR REPORTE
    # ===============================================
    
    def generar_reporte(
        self,
        data: ReporteGenerar,
        usuario_id: int
    ) -> ReporteGuardado:
        """
        Generar y guardar reporte completo.
        
        Args:
            data: Datos para generar el reporte
            usuario_id: ID del usuario que genera
        
        Returns:
            Reporte guardado
        """
        # Generar preview (incluye validaciones)
        preview = self.generar_preview(data)
        
        # Obtener recaudos
        recaudos = self.obtener_recaudos_fecha(data.fecha_recaudo)
        
        # Preparar datos de máquinas
        maquinas_tabla1_json = []
        maquinas_tabla2_json = []
        
        for recaudo in recaudos:
            maquina_data = {
                "id": recaudo.maquina_id,
                "nombre": recaudo.maquina.nombre,
                "utilidad_f": float(recaudo.utilidad_f),
                "utilidad_j": float(recaudo.utilidad_j),
                "numero_recaudo": recaudo.numero_recaudo
            }
            
            if recaudo.maquina_id in data.maquinas_tabla2_ids:
                maquinas_tabla2_json.append(maquina_data)
            else:
                maquinas_tabla1_json.append(maquina_data)
        
        # Calcular totales
        totales = ReporteGuardado.calcular_totales(
            maquinas_tabla1_json,
            maquinas_tabla2_json,
            preview.gasto_transporte_vigente
        )

        usuario = self.db.query(Usuario).filter(Usuario.id == usuario_id).first()
        usuario_nombre = usuario.nombre_completo if usuario and usuario.nombre_completo else usuario.username if usuario else "Sistema"
        
        # Crear datos completos (JSON con toda la información)
        datos_completos = {
            "fecha_reporte": data.fecha_recaudo.isoformat(),
            "numero_recaudo": preview.numero_recaudo,
            "maquinas_tabla1": maquinas_tabla1_json,
            "maquinas_tabla2": maquinas_tabla2_json,
            "cantidad_maquinas_tabla1": len(maquinas_tabla1_json),  # ← AGREGAR
            "cantidad_maquinas_tabla2": len(maquinas_tabla2_json),            
            "subtotal_tabla1": totales["subtotal_tabla1"],
            "gasto_energia_vigente": float(preview.gasto_energia_vigente),
            "gasto_energia_total_aplicado": float(preview.gasto_energia_total_aplicado),
            "gasto_transporte_aplicado": float(preview.gasto_transporte_vigente),
            "total_tabla1": totales["total_tabla1"],
            "total_tabla2": totales["total_tabla2"],
            "total_general": totales["total_general"],
            "usuario_id": usuario_id,
            "usuario_nombre": usuario_nombre,
            "fecha_generacion": datetime.now().isoformat()
        }
        
        # Crear reporte
        nuevo_reporte = ReporteGuardado(
            fecha_reporte=data.fecha_recaudo,
            numero_recaudo=preview.numero_recaudo,
            maquinas_tabla1=maquinas_tabla1_json,
            subtotal_tabla1=totales["subtotal_tabla1"],
            gasto_transporte_aplicado=preview.gasto_transporte_vigente,
            total_tabla1=totales["total_tabla1"],
            maquinas_tabla2=maquinas_tabla2_json,
            total_tabla2=totales["total_tabla2"],
            total_general=totales["total_general"],
            gasto_energia_vigente=preview.gasto_energia_vigente,
            gasto_transporte_vigente=preview.gasto_transporte_vigente,
            datos_completos=datos_completos,
            usuario_id=usuario_id
        )
        
        self.db.add(nuevo_reporte)
        self.db.commit()
        self.db.refresh(nuevo_reporte)
        
        logger.info(f"Reporte generado: ID {nuevo_reporte.id}, Fecha {data.fecha_recaudo}, Total ${totales['total_general']:,.2f}")
        
        return nuevo_reporte
    
    # ===============================================
    # OBTENER REPORTE POR ID
    # ===============================================
    
    def obtener_reporte(self, reporte_id: int) -> ReporteGuardado:
        """
        Obtener reporte por ID.
        
        Args:
            reporte_id: ID del reporte
        
        Returns:
            Reporte
        """
        reporte = self.db.query(ReporteGuardado).filter(
            ReporteGuardado.id == reporte_id
        ).first()
        
        if not reporte:
            raise ValueError(f"No existe reporte con ID {reporte_id}")
        
        return reporte
    
    # ===============================================
    # LISTAR REPORTES
    # ===============================================
    
    def listar_reportes(
        self,
        skip: int = 0,
        limit: int = 100,
        fecha_desde: date = None,
        fecha_hasta: date = None
    ) -> List[ReporteGuardado]:
        """
        Listar reportes con filtros.
        
        Args:
            skip: Registros a saltar
            limit: Límite de registros
            fecha_desde: Fecha desde
            fecha_hasta: Fecha hasta
        
        Returns:
            Lista de reportes
        """
        query = self.db.query(ReporteGuardado)
        
        if fecha_desde:
            query = query.filter(ReporteGuardado.fecha_reporte >= fecha_desde)
        
        if fecha_hasta:
            query = query.filter(ReporteGuardado.fecha_reporte <= fecha_hasta)
        
        return query.order_by(ReporteGuardado.fecha_reporte.desc()).offset(skip).limit(limit).all()