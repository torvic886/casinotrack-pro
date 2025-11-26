"""
===============================================
CASINOTRACK PRO - SERVICE: AUDITORÍA
Lógica de negocio para auditoría
===============================================
"""

from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc
from typing import Optional, Dict, List, Any
from datetime import datetime, date
import logging

from app.models.auditoria import Auditoria
from app.models.usuario import Usuario

logger = logging.getLogger(__name__)


class AuditoriaService:
    """Servicio para gestión de auditoría"""
    
    def __init__(self, db: Session):
        self.db = db
    
    # ===============================================
    # REGISTRAR ACCIÓN
    # ===============================================
    
    def registrar_accion(
        self,
        accion: str,
        usuario_id: Optional[int] = None,
        tabla_afectada: Optional[str] = None,
        registro_afectado_id: Optional[int] = None,
        datos_anteriores: Optional[Dict[str, Any]] = None,
        datos_nuevos: Optional[Dict[str, Any]] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> Auditoria:
        """
        Registrar una acción en la auditoría.
        
        Args:
            accion: Acción realizada
            usuario_id: ID del usuario
            tabla_afectada: Tabla afectada
            registro_afectado_id: ID del registro afectado
            datos_anteriores: Datos antes del cambio
            datos_nuevos: Datos después del cambio
            ip_address: IP del usuario
            user_agent: User agent
        
        Returns:
            Registro de auditoría creado
        """
        # Crear log
        log_data = Auditoria.crear_log(
            accion=accion,
            usuario_id=usuario_id,
            tabla_afectada=tabla_afectada,
            registro_afectado_id=registro_afectado_id,
            datos_anteriores=datos_anteriores,
            datos_nuevos=datos_nuevos,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        auditoria = Auditoria(**log_data)
        
        self.db.add(auditoria)
        self.db.commit()
        self.db.refresh(auditoria)
        
        logger.info(f"Auditoría registrada: {accion} - Usuario ID: {usuario_id}")
        
        return auditoria
    
    # ===============================================
    # REGISTRAR LOGIN
    # ===============================================
    
    def registrar_login(
        self,
        usuario_id: int,
        username: str,
        exitoso: bool,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> Auditoria:
        """
        Registrar intento de login.
        
        Args:
            usuario_id: ID del usuario
            username: Username
            exitoso: Si el login fue exitoso
            ip_address: IP del usuario
            user_agent: User agent
        
        Returns:
            Registro de auditoría
        """
        accion = "login" if exitoso else "login_fallido"
        
        datos_nuevos = {
            "username": username,
            "exitoso": exitoso,
            "timestamp": datetime.now().isoformat()
        }
        
        return self.registrar_accion(
            accion=accion,
            usuario_id=usuario_id if exitoso else None,
            tabla_afectada="usuarios",
            datos_nuevos=datos_nuevos,
            ip_address=ip_address,
            user_agent=user_agent
        )
    
    # ===============================================
    # REGISTRAR LOGOUT
    # ===============================================
    
    def registrar_logout(
        self,
        usuario_id: int,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> Auditoria:
        """
        Registrar logout.
        
        Args:
            usuario_id: ID del usuario
            ip_address: IP del usuario
            user_agent: User agent
        
        Returns:
            Registro de auditoría
        """
        return self.registrar_accion(
            accion="logout",
            usuario_id=usuario_id,
            tabla_afectada="usuarios",
            ip_address=ip_address,
            user_agent=user_agent
        )
    
    # ===============================================
    # REGISTRAR CAMBIO EN CONFIGURACIÓN
    # ===============================================
    
    def registrar_cambio_configuracion(
        self,
        usuario_id: int,
        configuracion_id: int,
        nombre_config: str,
        valor_anterior: float,
        valor_nuevo: float,
        ip_address: Optional[str] = None
    ) -> Auditoria:
        """
        Registrar cambio en configuración.
        
        Args:
            usuario_id: ID del usuario
            configuracion_id: ID de la configuración
            nombre_config: Nombre de la configuración
            valor_anterior: Valor anterior
            valor_nuevo: Valor nuevo
            ip_address: IP del usuario
        
        Returns:
            Registro de auditoría
        """
        return self.registrar_accion(
            accion="modificar_configuracion",
            usuario_id=usuario_id,
            tabla_afectada="configuraciones",
            registro_afectado_id=configuracion_id,
            datos_anteriores={"nombre": nombre_config, "valor": valor_anterior},
            datos_nuevos={"nombre": nombre_config, "valor": valor_nuevo},
            ip_address=ip_address
        )
    
    # ===============================================
    # REGISTRAR CREACIÓN DE MÁQUINA
    # ===============================================
    
    def registrar_crear_maquina(
        self,
        usuario_id: int,
        maquina_id: int,
        nombre_maquina: str,
        ip_address: Optional[str] = None
    ) -> Auditoria:
        """
        Registrar creación de máquina.
        
        Args:
            usuario_id: ID del usuario
            maquina_id: ID de la máquina
            nombre_maquina: Nombre de la máquina
            ip_address: IP del usuario
        
        Returns:
            Registro de auditoría
        """
        return self.registrar_accion(
            accion="crear_maquina",
            usuario_id=usuario_id,
            tabla_afectada="maquinas",
            registro_afectado_id=maquina_id,
            datos_nuevos={"nombre": nombre_maquina},
            ip_address=ip_address
        )
    
    # ===============================================
    # REGISTRAR RECAUDO
    # ===============================================
    
    def registrar_recaudo(
        self,
        usuario_id: int,
        recaudo_id: int,
        maquina_nombre: str,
        numero_recaudo: int,
        utilidad_total: float,
        ip_address: Optional[str] = None
    ) -> Auditoria:
        """
        Registrar recaudo.
        
        Args:
            usuario_id: ID del usuario
            recaudo_id: ID del recaudo
            maquina_nombre: Nombre de la máquina
            numero_recaudo: Número de recaudo
            utilidad_total: Utilidad total
            ip_address: IP del usuario
        
        Returns:
            Registro de auditoría
        """
        return self.registrar_accion(
            accion="registrar_recaudo",
            usuario_id=usuario_id,
            tabla_afectada="recaudos",
            registro_afectado_id=recaudo_id,
            datos_nuevos={
                "maquina": maquina_nombre,
                "numero_recaudo": numero_recaudo,
                "utilidad_total": utilidad_total
            },
            ip_address=ip_address
        )
    
    # ===============================================
    # REGISTRAR GENERACIÓN DE REPORTE
    # ===============================================
    
    def registrar_generar_reporte(
        self,
        usuario_id: int,
        reporte_id: int,
        fecha_reporte: date,
        total_general: float,
        ip_address: Optional[str] = None
    ) -> Auditoria:
        """
        Registrar generación de reporte.
        
        Args:
            usuario_id: ID del usuario
            reporte_id: ID del reporte
            fecha_reporte: Fecha del reporte
            total_general: Total general
            ip_address: IP del usuario
        
        Returns:
            Registro de auditoría
        """
        return self.registrar_accion(
            accion="generar_reporte",
            usuario_id=usuario_id,
            tabla_afectada="reportes_guardados",
            registro_afectado_id=reporte_id,
            datos_nuevos={
                "fecha_reporte": fecha_reporte.isoformat(),
                "total_general": total_general
            },
            ip_address=ip_address
        )
    
    # ===============================================
    # OBTENER LOG DE AUDITORÍA
    # ===============================================
    
    def obtener_log(
        self,
        skip: int = 0,
        limit: int = 100,
        usuario_id: Optional[int] = None,
        accion: Optional[str] = None,
        tabla_afectada: Optional[str] = None,
        fecha_desde: Optional[datetime] = None,
        fecha_hasta: Optional[datetime] = None
    ) -> List[Auditoria]:
        """
        Obtener log de auditoría con filtros.
        
        Args:
            skip: Registros a saltar
            limit: Límite de registros
            usuario_id: Filtrar por usuario
            accion: Filtrar por acción
            tabla_afectada: Filtrar por tabla
            fecha_desde: Fecha desde
            fecha_hasta: Fecha hasta
        
        Returns:
            Lista de registros de auditoría
        """
        query = self.db.query(Auditoria)
        
        # Aplicar filtros
        if usuario_id:
            query = query.filter(Auditoria.usuario_id == usuario_id)
        
        if accion:
            query = query.filter(Auditoria.accion == accion)
        
        if tabla_afectada:
            query = query.filter(Auditoria.tabla_afectada == tabla_afectada)
        
        if fecha_desde:
            query = query.filter(Auditoria.timestamp >= fecha_desde)
        
        if fecha_hasta:
            query = query.filter(Auditoria.timestamp <= fecha_hasta)
        
        # Ordenar por más reciente primero
        return query.order_by(desc(Auditoria.timestamp)).offset(skip).limit(limit).all()
    
    # ===============================================
    # OBTENER ACCIONES CRÍTICAS
    # ===============================================
    
    def obtener_acciones_criticas(
        self,
        dias: int = 7,
        limit: int = 50
    ) -> List[Auditoria]:
        """
        Obtener acciones críticas recientes.
        
        Args:
            dias: Días hacia atrás
            limit: Límite de registros
        
        Returns:
            Lista de acciones críticas
        """
        fecha_desde = datetime.now() - timedelta(days=dias)
        
        acciones_criticas = Auditoria.acciones_criticas()
        
        return self.db.query(Auditoria).filter(
            and_(
                Auditoria.timestamp >= fecha_desde,
                Auditoria.accion.in_(acciones_criticas)
            )
        ).order_by(desc(Auditoria.timestamp)).limit(limit).all()
    
    # ===============================================
    # ESTADÍSTICAS DE AUDITORÍA
    # ===============================================
    
    def obtener_estadisticas(
        self,
        fecha_desde: Optional[datetime] = None,
        fecha_hasta: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """
        Obtener estadísticas de auditoría.
        
        Args:
            fecha_desde: Fecha desde
            fecha_hasta: Fecha hasta
        
        Returns:
            Diccionario con estadísticas
        """
        query = self.db.query(Auditoria)
        
        if fecha_desde:
            query = query.filter(Auditoria.timestamp >= fecha_desde)
        
        if fecha_hasta:
            query = query.filter(Auditoria.timestamp <= fecha_hasta)
        
        total_acciones = query.count()
        
        # Contar por acción
        from sqlalchemy import func
        acciones_count = query.with_entities(
            Auditoria.accion,
            func.count(Auditoria.id).label('count')
        ).group_by(Auditoria.accion).all()
        
        # Contar por usuario
        usuarios_count = query.with_entities(
            Auditoria.usuario_id,
            func.count(Auditoria.id).label('count')
        ).group_by(Auditoria.usuario_id).all()
        
        return {
            "total_acciones": total_acciones,
            "acciones_por_tipo": {accion: count for accion, count in acciones_count},
            "acciones_por_usuario": {usuario_id: count for usuario_id, count in usuarios_count}
        }