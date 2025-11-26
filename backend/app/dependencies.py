"""
===============================================
CASINOTRACK PRO - DEPENDENCIES
Dependencies compartidos para FastAPI
===============================================
"""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import Optional

from app.database import get_db
from app.models.usuario import Usuario
from app.core.security import get_usuario_from_token

security = HTTPBearer()

# ===============================================
# DEPENDENCY: OBTENER USUARIO ACTUAL
# ===============================================

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> Usuario:
    """
    Obtener usuario actual desde el token JWT.
    
    Args:
        credentials: Credenciales HTTP Bearer
        db: Sesión de base de datos
    
    Returns:
        Usuario autenticado
    
    Raises:
        HTTPException: Si el token es inválido o el usuario no existe
    """
    token = credentials.credentials
    
    # Verificar y extraer datos del token
    usuario_data = get_usuario_from_token(token)
    
    if not usuario_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    # Obtener usuario de la base de datos
    usuario = db.query(Usuario).filter(
        Usuario.id == usuario_data["usuario_id"]
    ).first()
    
    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario no encontrado"
        )
    
    if not usuario.activo:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Usuario desactivado"
        )
    
    return usuario

# ===============================================
# DEPENDENCY: VERIFICAR ADMIN
# ===============================================

async def get_current_admin(
    current_user: Usuario = Depends(get_current_user)
) -> Usuario:
    """
    Verificar que el usuario actual sea administrador.
    
    Args:
        current_user: Usuario actual
    
    Returns:
        Usuario administrador
    
    Raises:
        HTTPException: Si el usuario no es admin
    """
    if not current_user.es_admin():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Se requieren permisos de administrador"
        )
    
    return current_user

# ===============================================
# DEPENDENCY: OBTENER USUARIO OPCIONAL
# ===============================================

async def get_current_user_optional(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: Session = Depends(get_db)
) -> Optional[Usuario]:
    """
    Obtener usuario actual si hay token, None si no.
    Útil para endpoints que funcionan con o sin autenticación.
    
    Args:
        credentials: Credenciales HTTP Bearer (opcional)
        db: Sesión de base de datos
    
    Returns:
        Usuario autenticado o None
    """
    if not credentials:
        return None
    
    try:
        return await get_current_user(credentials, db)
    except HTTPException:
        return None

# ===============================================
# DEPENDENCY: PAGINACIÓN
# ===============================================

async def get_pagination_params(
    skip: int = 0,
    limit: int = 100
) -> dict:
    """
    Obtener parámetros de paginación validados.
    
    Args:
        skip: Registros a saltar
        limit: Límite de registros
    
    Returns:
        Diccionario con parámetros validados
    
    Raises:
        HTTPException: Si los parámetros son inválidos
    """
    if skip < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El parámetro 'skip' debe ser mayor o igual a 0"
        )
    
    if limit < 1:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El parámetro 'limit' debe ser mayor a 0"
        )
    
    if limit > 1000:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El parámetro 'limit' no puede ser mayor a 1000"
        )
    
    return {"skip": skip, "limit": limit}