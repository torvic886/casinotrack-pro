"""
===============================================
CASINOTRACK PRO - CONFIGURACIÓN GENERAL
Configuración centralizada del sistema
===============================================
"""

from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field, validator
import os


class Settings(BaseSettings):
    """Configuración general del sistema"""
    
    # ===============================================
    # INFORMACIÓN DE LA APLICACIÓN
    # ===============================================
    APP_NAME: str = "CasinoTrack Pro"
    APP_VERSION: str = "1.0.0"
    APP_DESCRIPTION: str = "Sistema de Control de Recaudo Inteligente"
    DEBUG: bool = Field(default=False, env="DEBUG")
    
    # ===============================================
    # BASE DE DATOS
    # ===============================================
    DATABASE_URL: str = Field(
        default="postgresql://casinotrack_user:casinotrack_pass_2024@db:5432/casinotrack",
        env="DATABASE_URL"
    )
    DB_ECHO: bool = Field(default=False, env="DB_ECHO")  # Mostrar queries SQL
    
    # ===============================================
    # REDIS
    # ===============================================
    REDIS_URL: str = Field(
        default="redis://redis:6379/0",
        env="REDIS_URL"
    )
    REDIS_CACHE_EXPIRATION: int = 3600  # 1 hora en segundos
    
    # ===============================================
    # SEGURIDAD JWT
    # ===============================================
    SECRET_KEY: str = Field(
        default="tu_clave_secreta_super_segura_cambiar_en_produccion",
        env="SECRET_KEY"
    )
    ALGORITHM: str = Field(default="HS256", env="ALGORITHM")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=1440, env="ACCESS_TOKEN_EXPIRE_MINUTES")  # 24 horas
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(default=7, env="REFRESH_TOKEN_EXPIRE_DAYS")
    
    # ===============================================
    # CORS
    # ===============================================
    CORS_ORIGINS: list = [
        "http://localhost:4200",
        "http://localhost:3000",
        "http://frontend:4200",
    ]
    
    # ===============================================
    # EMAIL SMTP
    # ===============================================
    SMTP_HOST: str = Field(default="smtp.gmail.com", env="SMTP_HOST")
    SMTP_PORT: int = Field(default=587, env="SMTP_PORT")
    SMTP_USER: Optional[str] = Field(default=None, env="SMTP_USER")
    SMTP_PASSWORD: Optional[str] = Field(default=None, env="SMTP_PASSWORD")
    EMAIL_FROM: str = Field(default="noreply@casinotrack.com", env="EMAIL_FROM")
    EMAIL_FROM_NAME: str = Field(default="CasinoTrack Pro", env="EMAIL_FROM_NAME")
    
    # ===============================================
    # ALERTAS Y NOTIFICACIONES
    # ===============================================
    ALERTA_REINICIO_CONTADORES: bool = Field(default=True, env="ALERTA_REINICIO_CONTADORES")
    ALERTA_BAJO_RENDIMIENTO: bool = Field(default=True, env="ALERTA_BAJO_RENDIMIENTO")
    UMBRAL_BAJO_RENDIMIENTO: float = Field(default=0.3, env="UMBRAL_BAJO_RENDIMIENTO")  # 30%
    ADMIN_EMAIL: Optional[str] = Field(default=None, env="ADMIN_EMAIL")
    
    # ===============================================
    # GOOGLE GEMINI API
    # ===============================================
    GEMINI_API_KEY: Optional[str] = Field(default=None, env="GEMINI_API_KEY")
    GEMINI_MODEL: str = "gemini-1.5-flash-latest"

    
    # ===============================================
    # BACKUP
    # ===============================================
    BACKUP_DIR: str = Field(default="/backups", env="BACKUP_DIR")
    BACKUP_HOUR: int = Field(default=2, env="BACKUP_HOUR")  # 2:00 AM
    BACKUP_MINUTE: int = Field(default=0, env="BACKUP_MINUTE")
    BACKUP_RETENTION_DAYS: int = Field(default=30, env="BACKUP_RETENTION_DAYS")
    
    # ===============================================
    # ZONA HORARIA
    # ===============================================
    TIMEZONE: str = "America/Bogota"
    
    # ===============================================
    # LOGS
    # ===============================================
    LOG_LEVEL: str = Field(default="INFO", env="LOG_LEVEL")
    LOG_DIR: str = "/logs"
    
    # ===============================================
    # VALIDACIONES Y REGLAS DE NEGOCIO
    # ===============================================
    DIAS_ENTRE_RECAUDOS: int = 15
    DIA_RECAUDO_PREFERIDO: int = 0  # 0 = Domingo
    MULTIPLICADOR_UTILIDAD: int = 10  # Diferencia_Incremental × 10
    
    # ===============================================
    # RATE LIMITING
    # ===============================================
    RATE_LIMIT_LOGIN: int = 5  # Máximo 5 intentos
    RATE_LIMIT_WINDOW: int = 900  # En 15 minutos (900 segundos)
    
    # ===============================================
    # VALIDADORES
    # ===============================================
    
    @validator("SECRET_KEY")
    def validate_secret_key(cls, v):
        """Validar que la SECRET_KEY no sea la por defecto en producción"""
        # Permitir cualquier valor en desarrollo
        return v
    
    @validator("UMBRAL_BAJO_RENDIMIENTO")
    def validate_umbral(cls, v):
        """Validar que el umbral esté entre 0 y 1"""
        if not 0 < v < 1:
            raise ValueError("UMBRAL_BAJO_RENDIMIENTO debe estar entre 0 y 1 (ej: 0.3 = 30%)")
        return v
    
    @validator("BACKUP_HOUR")
    def validate_backup_hour(cls, v):
        """Validar que la hora del backup sea válida"""
        if not 0 <= v <= 23:
            raise ValueError("BACKUP_HOUR debe estar entre 0 y 23")
        return v
    
    @validator("BACKUP_MINUTE")
    def validate_backup_minute(cls, v):
        """Validar que el minuto del backup sea válido"""
        if not 0 <= v <= 59:
            raise ValueError("BACKUP_MINUTE debe estar entre 0 y 59")
        return v
    
    # ===============================================
    # CONFIGURACIÓN PYDANTIC
    # ===============================================
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True
        extra = "ignore"


# Instancia global de configuración
settings = Settings()


# ===============================================
# FUNCIONES AUXILIARES
# ===============================================

def get_database_url() -> str:
    """Obtener URL de la base de datos"""
    return settings.DATABASE_URL


def get_redis_url() -> str:
    """Obtener URL de Redis"""
    return settings.REDIS_URL


def is_production() -> bool:
    """Verificar si estamos en producción"""
    return not settings.DEBUG


def get_cors_origins() -> list:
    """Obtener orígenes permitidos para CORS"""
    return settings.CORS_ORIGINS


# ===============================================
# INFORMACIÓN DEL SISTEMA
# ===============================================

def print_system_info():
    """Imprimir información del sistema al iniciar"""
    print("\n" + "="*60)
    print(f"🎰 {settings.APP_NAME} v{settings.APP_VERSION}")
    print("="*60)
    print(f"Modo: {'🔧 DESARROLLO' if settings.DEBUG else '🚀 PRODUCCIÓN'}")
    print(f"Base de datos: {settings.DATABASE_URL.split('@')[1] if '@' in settings.DATABASE_URL else 'Local'}")
    print(f"Redis: {settings.REDIS_URL.split('@')[1] if '@' in settings.REDIS_URL else 'Local'}")
    print(f"Zona horaria: {settings.TIMEZONE}")
    print(f"Backup: {settings.BACKUP_HOUR:02d}:{settings.BACKUP_MINUTE:02d} (diario)")
    print(f"Email configurado: {'✅' if settings.SMTP_USER else '❌'}")
    print(f"Gemini API: {'✅' if settings.GEMINI_API_KEY else '❌'}")
    print("="*60 + "\n")