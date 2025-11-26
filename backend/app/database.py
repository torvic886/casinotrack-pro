"""
===============================================
CASINOTRACK PRO - CONEXIÓN A BASE DE DATOS
Configuración de SQLAlchemy y sesiones
===============================================
"""

from sqlalchemy import create_engine, event
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool
from typing import Generator
import logging

from config import settings

# Configurar logger
logger = logging.getLogger(__name__)

# ===============================================
# CONFIGURACIÓN DEL ENGINE
# ===============================================

# Crear engine de SQLAlchemy con pool de conexiones
engine = create_engine(
    settings.DATABASE_URL,
    poolclass=QueuePool,
    pool_size=5,  # Número de conexiones permanentes
    max_overflow=10,  # Conexiones adicionales bajo carga
    pool_timeout=30,  # Timeout para obtener conexión
    pool_recycle=3600,  # Reciclar conexiones cada hora
    pool_pre_ping=True,  # Verificar conexión antes de usar
    echo=settings.DB_ECHO,  # Mostrar queries SQL si está en DEBUG
    connect_args={
        "options": "-c timezone=America/Bogota"  # Zona horaria Colombia
    }
)

# ===============================================
# SESSION FACTORY
# ===============================================

# Crear SessionLocal para transacciones
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# ===============================================
# BASE DECLARATIVA
# ===============================================

# Base para modelos ORM
Base = declarative_base()

# ===============================================
# DEPENDENCY INJECTION
# ===============================================

def get_db() -> Generator[Session, None, None]:
    """
    Dependency para obtener sesión de base de datos.
    Se usa en endpoints de FastAPI.
    
    Uso:
        @app.get("/items")
        def read_items(db: Session = Depends(get_db)):
            return db.query(Item).all()
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ===============================================
# EVENT LISTENERS
# ===============================================

@event.listens_for(engine, "connect")
def set_timezone(dbapi_conn, connection_record):
    """
    Establecer zona horaria al conectar a la base de datos.
    Esto asegura que todas las fechas se manejen en hora de Colombia.
    """
    cursor = dbapi_conn.cursor()
    cursor.execute("SET timezone='America/Bogota'")
    cursor.close()
    logger.debug("Zona horaria establecida: America/Bogota")


@event.listens_for(engine, "connect")
def receive_connect(dbapi_conn, connection_record):
    """Log cuando se establece una conexión"""
    logger.debug("Nueva conexión a la base de datos establecida")


@event.listens_for(engine, "close")
def receive_close(dbapi_conn, connection_record):
    """Log cuando se cierra una conexión"""
    logger.debug("Conexión a la base de datos cerrada")


# ===============================================
# FUNCIONES DE UTILIDAD
# ===============================================

def init_db():
    """
    Inicializar base de datos.
    Crear todas las tablas definidas en los modelos.
    
    NOTA: Solo usar en desarrollo.
    En producción usar Alembic para migraciones.
    """
    logger.info("Inicializando base de datos...")
    
    # Importar todos los modelos para que sean registrados
    from app.models import (
        usuario, maquina, recaudo, configuracion, 
        reporte, historial, auditoria
    )
    
    # Crear todas las tablas
    Base.metadata.create_all(bind=engine)
    logger.info("✅ Base de datos inicializada correctamente")


def drop_all_tables():
    """
    ⚠️ PELIGRO: Eliminar TODAS las tablas.
    Solo usar en desarrollo para reset completo.
    """
    logger.warning("⚠️ ELIMINANDO TODAS LAS TABLAS...")
    Base.metadata.drop_all(bind=engine)
    logger.warning("❌ Todas las tablas eliminadas")


def check_db_connection() -> bool:  # ← CAMBIAR EL NOMBRE AQUÍ
    """
    Verificar conexión a la base de datos.
    
    Returns:
        bool: True si la conexión es exitosa, False en caso contrario
    """
    try:
        from sqlalchemy import text  # ← AGREGAR ESTE IMPORT
        # Intentar ejecutar una query simple
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))  # ← AGREGAR text()
        logger.info("✅ Conexión a base de datos exitosa")
        return True
    except Exception as e:
        logger.error(f"❌ Error al conectar a base de datos: {str(e)}")
        return False


def get_db_info() -> dict:
    """
    Obtener información de la base de datos.
    
    Returns:
        dict: Información de la base de datos
    """
    try:
        from sqlalchemy import text  # ← AGREGAR IMPORT
        
        with engine.connect() as conn:
            # Obtener versión de PostgreSQL
            version = conn.execute(text("SELECT version()")).scalar()  # ← AGREGAR text()
            
            # Obtener zona horaria
            timezone = conn.execute(text("SHOW timezone")).scalar()  # ← AGREGAR text()
            
            # Obtener tamaño de la base de datos
            size_query = text("""
                SELECT pg_size_pretty(pg_database_size(current_database()))
            """)  # ← ENVOLVER EN text()
            size = conn.execute(size_query).scalar()
            
            return {
                "version": version.split(",")[0],
                "timezone": timezone,
                "size": size,
                "connected": True
            }
    except Exception as e:
        logger.error(f"Error al obtener info de BD: {str(e)}")
        return {
            "connected": False,
            "error": str(e)
        }


# ===============================================
# CONTEXT MANAGER PARA TRANSACCIONES
# ===============================================

class DatabaseSession:
    """
    Context manager para manejar sesiones de base de datos.
    
    Uso:
        with DatabaseSession() as db:
            user = db.query(Usuario).first()
    """
    
    def __enter__(self) -> Session:
        self.db = SessionLocal()
        return self.db
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            # Si hubo error, hacer rollback
            self.db.rollback()
            logger.error(f"Rollback por error: {exc_val}")
        else:
            # Si todo OK, hacer commit
            self.db.commit()
        
        self.db.close()


# ===============================================
# HEALTH CHECK
# ===============================================

async def health_check() -> dict:
    """
    Health check de la base de datos.
    Para usar en endpoint /health
    
    Returns:
        dict: Estado de la base de datos
    """
    try:
        from sqlalchemy import text  # ← AGREGAR
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))  # ← AGREGAR text()
        
        return {
            "database": "healthy",
            "message": "Conexión a base de datos exitosa"
        }
    except Exception as e:
        return {
            "database": "unhealthy",
            "message": f"Error: {str(e)}"
        }


# ===============================================
# LOG DE INICIO
# ===============================================

def close_db_connections():
    """
    Cerrar todas las conexiones del pool.
    Útil para shutdown de la aplicación.
    """
    try:
        engine.dispose()
        logger.info("✅ Conexiones de base de datos cerradas")
    except Exception as e:
        logger.error(f"Error al cerrar conexiones: {str(e)}")

if check_db_connection():  # ← CAMBIAR EL NOMBRE AQUÍ TAMBIÉN
    db_info = get_db_info()
    logger.info(f"PostgreSQL: {db_info.get('version', 'Desconocida')}")
    logger.info(f"Zona horaria: {db_info.get('timezone', 'Desconocida')}")
    logger.info(f"Tamaño BD: {db_info.get('size', 'Desconocido')}")
else:
    logger.error("❌ No se pudo conectar a la base de datos al iniciar")