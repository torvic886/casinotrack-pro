"""
===============================================
CASINOTRACK PRO - CORE: EMAIL SERVICE
Servicio de envío de emails
===============================================
"""

import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Optional
import logging

from config import settings

logger = logging.getLogger(__name__)


# ===============================================
# CLASE EMAIL SERVICE
# ===============================================

class EmailService:
    """Servicio para envío de emails"""
    
    def __init__(self):
        self.smtp_host = settings.SMTP_HOST
        self.smtp_port = settings.SMTP_PORT
        self.smtp_user = settings.SMTP_USER
        self.smtp_password = settings.SMTP_PASSWORD
        self.email_from = settings.EMAIL_FROM
        self.email_from_name = settings.EMAIL_FROM_NAME
    
    async def send_email(
        self,
        to_email: str,
        subject: str,
        body: str,
        html: bool = False
    ) -> bool:
        """
        Enviar email.
        
        Args:
            to_email: Email del destinatario
            subject: Asunto del email
            body: Cuerpo del email
            html: Si el cuerpo es HTML
        
        Returns:
            True si se envió exitosamente, False si no
        """
        try:
            # Crear mensaje
            message = MIMEMultipart("alternative")
            message["From"] = f"{self.email_from_name} <{self.email_from}>"
            message["To"] = to_email
            message["Subject"] = subject
            
            # Agregar cuerpo
            if html:
                part = MIMEText(body, "html")
            else:
                part = MIMEText(body, "plain")
            
            message.attach(part)
            
            # Enviar email
            await aiosmtplib.send(
                message,
                hostname=self.smtp_host,
                port=self.smtp_port,
                username=self.smtp_user,
                password=self.smtp_password,
                start_tls=True
            )
            
            logger.info(f"Email enviado exitosamente a {to_email}")
            return True
            
        except Exception as e:
            logger.error(f"Error al enviar email a {to_email}: {str(e)}")
            return False
    
    async def send_multiple_emails(
        self,
        to_emails: List[str],
        subject: str,
        body: str,
        html: bool = False
    ) -> int:
        """
        Enviar email a múltiples destinatarios.
        
        Args:
            to_emails: Lista de emails
            subject: Asunto
            body: Cuerpo
            html: Si es HTML
        
        Returns:
            Cantidad de emails enviados exitosamente
        """
        sent_count = 0
        
        for email in to_emails:
            if await self.send_email(email, subject, body, html):
                sent_count += 1
        
        return sent_count


# ===============================================
# INSTANCIA GLOBAL
# ===============================================

email_service = EmailService()


# ===============================================
# FUNCIONES DE PLANTILLAS DE EMAIL
# ===============================================

async def send_alerta_reinicio_contadores(
    maquina_nombre: str,
    admin_email: str
) -> bool:
    """
    Enviar alerta de reinicio de contadores.
    
    Args:
        maquina_nombre: Nombre de la máquina
        admin_email: Email del administrador
    
    Returns:
        True si se envió, False si no
    """
    if not settings.ALERTA_REINICIO_CONTADORES:
        return False
    
    subject = f"🔄 Reinicio de Contadores - {maquina_nombre}"
    
    body = f"""
    <html>
    <body style="font-family: Arial, sans-serif;">
        <h2 style="color: #6B46C1;">🎰 CasinoTrack Pro</h2>
        <h3>Reinicio Automático de Contadores</h3>
        
        <p>La máquina <strong>{maquina_nombre}</strong> ha completado su ciclo de 3 recaudos.</p>
        
        <div style="background-color: #f3f4f6; padding: 15px; border-radius: 5px; margin: 20px 0;">
            <p><strong>✅ Acción realizada:</strong></p>
            <ul>
                <li>Los contadores In y Out se han reiniciado a cero</li>
                <li>El historial completo se guardó correctamente</li>
                <li>La máquina está lista para un nuevo ciclo</li>
            </ul>
        </div>
        
        <p>Este es un proceso automático del sistema.</p>
        
        <hr style="margin: 30px 0;">
        <p style="color: #6b7280; font-size: 12px;">
            Este correo fue enviado automáticamente por CasinoTrack Pro.<br>
            Fecha: {datetime.now().strftime("%d/%m/%Y %H:%M")} (Colombia)
        </p>
    </body>
    </html>
    """
    
    return await email_service.send_email(admin_email, subject, body, html=True)


async def send_alerta_bajo_rendimiento(
    maquina_nombre: str,
    promedio_actual: float,
    promedio_historico: float,
    porcentaje_diferencia: float,
    admin_email: str
) -> bool:
    """
    Enviar alerta de bajo rendimiento.
    
    Args:
        maquina_nombre: Nombre de la máquina
        promedio_actual: Promedio actual
        promedio_historico: Promedio histórico
        porcentaje_diferencia: Porcentaje de diferencia
        admin_email: Email del administrador
    
    Returns:
        True si se envió, False si no
    """
    if not settings.ALERTA_BAJO_RENDIMIENTO:
        return False
    
    subject = f"⚠️ Alerta de Bajo Rendimiento - {maquina_nombre}"
    
    body = f"""
    <html>
    <body style="font-family: Arial, sans-serif;">
        <h2 style="color: #6B46C1;">🎰 CasinoTrack Pro</h2>
        <h3 style="color: #F59E0B;">⚠️ Alerta de Bajo Rendimiento</h3>
        
        <p>La máquina <strong>{maquina_nombre}</strong> está mostrando un rendimiento significativamente bajo.</p>
        
        <div style="background-color: #FEF3C7; padding: 15px; border-radius: 5px; margin: 20px 0; border-left: 4px solid #F59E0B;">
            <p><strong>📊 Análisis:</strong></p>
            <ul>
                <li><strong>Promedio actual:</strong> ${promedio_actual:,.2f}</li>
                <li><strong>Promedio histórico:</strong> ${promedio_historico:,.2f}</li>
                <li><strong>Diferencia:</strong> <span style="color: #DC2626;">{porcentaje_diferencia:.1f}%</span> por debajo</li>
            </ul>
        </div>
        
        <div style="background-color: #DBEAFE; padding: 15px; border-radius: 5px; margin: 20px 0;">
            <p><strong>💡 Recomendaciones:</strong></p>
            <ul>
                <li>Revisar el estado físico de la máquina</li>
                <li>Verificar que no haya errores técnicos</li>
                <li>Considerar reposicionamiento o cambio</li>
                <li>Analizar tendencia de los últimos meses</li>
            </ul>
        </div>
        
        <p>Revise el sistema para más detalles y análisis histórico.</p>
        
        <hr style="margin: 30px 0;">
        <p style="color: #6b7280; font-size: 12px;">
            Este correo fue enviado automáticamente por CasinoTrack Pro.<br>
            Fecha: {datetime.now().strftime("%d/%m/%Y %H:%M")} (Colombia)
        </p>
    </body>
    </html>
    """
    
    return await email_service.send_email(admin_email, subject, body, html=True)


async def send_reporte_generado(
    fecha_reporte: str,
    numero_recaudo: int,
    total_general: float,
    usuario_email: str
) -> bool:
    """
    Enviar notificación de reporte generado.
    
    Args:
        fecha_reporte: Fecha del reporte
        numero_recaudo: Número de recaudo
        total_general: Total general del reporte
        usuario_email: Email del usuario
    
    Returns:
        True si se envió, False si no
    """
    subject = f"📄 Reporte Generado - {fecha_reporte}"
    
    body = f"""
    <html>
    <body style="font-family: Arial, sans-serif;">
        <h2 style="color: #6B46C1;">🎰 CasinoTrack Pro</h2>
        <h3>Reporte de Recaudo Generado</h3>
        
        <p>Se ha generado exitosamente el reporte de recaudo.</p>
        
        <div style="background-color: #f3f4f6; padding: 15px; border-radius: 5px; margin: 20px 0;">
            <p><strong>📋 Detalles del Reporte:</strong></p>
            <ul>
                <li><strong>Fecha de recaudo:</strong> {fecha_reporte}</li>
                <li><strong>Número de recaudo:</strong> {numero_recaudo}</li>
                <li><strong>Total general:</strong> ${total_general:,.2f}</li>
            </ul>
        </div>
        
        <p>Puedes descargar el reporte en PDF o Excel desde el sistema.</p>
        
        <hr style="margin: 30px 0;">
        <p style="color: #6b7280; font-size: 12px;">
            Este correo fue enviado automáticamente por CasinoTrack Pro.<br>
            Fecha: {datetime.now().strftime("%d/%m/%Y %H:%M")} (Colombia)
        </p>
    </body>
    </html>
    """
    
    return await email_service.send_email(usuario_email, subject, body, html=True)


# ===============================================
# FUNCIÓN DE PRUEBA
# ===============================================

async def test_email_connection() -> bool:
    """
    Probar conexión de email.
    
    Returns:
        True si la conexión funciona, False si no
    """
    try:
        test_email = settings.ADMIN_EMAIL or settings.SMTP_USER
        
        if not test_email:
            logger.warning("No hay email configurado para prueba")
            return False
        
        subject = "🧪 Test de Conexión - CasinoTrack Pro"
        body = """
        <html>
        <body>
            <h2>Test de Conexión Email</h2>
            <p>Si recibes este correo, la configuración de email está correcta.</p>
        </body>
        </html>
        """
        
        return await email_service.send_email(test_email, subject, body, html=True)
        
    except Exception as e:
        logger.error(f"Error en test de email: {str(e)}")
        return False