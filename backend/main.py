"""
===============================================
CASINOTRACK PRO - MAIN APPLICATION
Punto de entrada de FastAPI
===============================================
"""

from fastapi import FastAPI, Request, status
from fastapi.openapi.utils import get_openapi
from fastapi.security import HTTPBearer
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from contextlib import asynccontextmanager
import logging
import sys
from datetime import datetime

from config import settings, print_system_info
from app.database import init_db, check_db_connection, close_db_connections
from app.api import api_router


# ===============================================
# CONFIGURAR LOGGING
# ===============================================

logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)

logger = logging.getLogger(__name__)


# ===============================================
# LIFESPAN CONTEXT
# ===============================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gestionar ciclo de vida de la aplicación."""
    logger.info("🚀 Iniciando CasinoTrack Pro...")

    print_system_info()

    if not check_db_connection():
        logger.error("❌ No se pudo conectar a la base de datos")
        sys.exit(1)

    try:
        init_db()
    except Exception as e:
        logger.error(f"❌ Error al inicializar base de datos: {str(e)}")
        sys.exit(1)

    logger.info("✅ Aplicación iniciada correctamente")

    yield

    logger.info("🛑 Cerrando CasinoTrack Pro...")
    close_db_connections()
    logger.info("✅ Aplicación cerrada correctamente")



# ===============================================
# CREAR APLICACIÓN FASTAPI
# ===============================================

app = FastAPI(
    title=settings.APP_NAME,
    description=settings.APP_DESCRIPTION,
    version=settings.APP_VERSION,
    lifespan=lifespan,
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
    swagger_ui_parameters={"persistAuthorization": True}
)


# ===============================================
# CUSTOM OPENAPI (CORREGIDO)
# ===============================================

def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description=settings.APP_DESCRIPTION,
        routes=app.routes,
    )

    # Asegurar que components existe
    if "components" not in openapi_schema:
        openapi_schema["components"] = {}

    if "securitySchemes" not in openapi_schema["components"]:
        openapi_schema["components"]["securitySchemes"] = {}

    openapi_schema["components"]["securitySchemes"]["HTTPBearer"] = {
        "type": "http",
        "scheme": "bearer",
        "bearerFormat": "JWT",
    }

    app.openapi_schema = openapi_schema
    return app.openapi_schema


# MUY IMPORTANTE: se asigna correctamente
app.openapi = custom_openapi



# ===============================================
# MIDDLEWARE CORS
# ===============================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



# ===============================================
# EXCEPTION HANDLERS
# ===============================================

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": exc.errors(),
            "body": exc.body,
            "message": "Error de validación de datos"
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    logger.error(f"Error no manejado: {str(exc)}", exc_info=True)

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "Error interno del servidor",
            "message": str(exc) if settings.DEBUG else "Ha ocurrido un error inesperado"
        }
    )



# ===============================================
# ROUTERS
# ===============================================

app.include_router(api_router, prefix="/api/v1")



# ===============================================
# ENDPOINTS BASE
# ===============================================

@app.get("/", tags=["Root"])
async def root():
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "description": settings.APP_DESCRIPTION,
        "status": "running",
        "timestamp": datetime.now().isoformat(),
        "docs": "/docs" if settings.DEBUG else None
    }


@app.get("/health", tags=["Health"])
async def health_check():
    db_status = check_db_connection()
    return {
        "status": "healthy" if db_status else "unhealthy",
        "database": "connected" if db_status else "disconnected",
        "timestamp": datetime.now().isoformat(),
        "version": settings.APP_VERSION
    }


@app.get("/info", tags=["Info"])
async def app_info():
    return {
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "description": settings.APP_DESCRIPTION,
        "timezone": settings.TIMEZONE,
        "debug_mode": settings.DEBUG,
        "features": {
            "email_configured": bool(settings.SMTP_USER),
            "gemini_configured": bool(settings.GEMINI_API_KEY),
            "backup_enabled": True,
            "alertas_enabled": settings.ALERTA_REINICIO_CONTADORES
        }
    }



# ===============================================
# ENTRY POINT
# ===============================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )
