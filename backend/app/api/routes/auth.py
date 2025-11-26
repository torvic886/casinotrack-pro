"""
===============================================
CASINOTRACK PRO - ROUTES: AUTENTICACIÓN
Endpoints de autenticación y tokens
===============================================
"""

from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import Optional
from fastapi.security import HTTPBearer

from app.database import get_db
from app.models.usuario import Usuario
from app.schemas.auth import LoginRequest, LoginResponse, RefreshTokenRequest, RefreshTokenResponse, UsuarioActual, LogoutResponse
from app.core.security import verify_password, generate_tokens, verify_token, get_usuario_from_token
from app.services.auditoria_service import AuditoriaService
from config import settings
from app.dependencies import get_current_user, get_current_admin

# router = APIRouter(tags=["Autenticación"])  # ← SIN prefix
# security = HTTPBearer()

router = APIRouter(tags=["Autenticación"])
security = HTTPBearer(auto_error=False) 


# ===============================================
# DEPENDENCY: OBTENER USUARIO ACTUAL
# ===============================================

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> Usuario:
    """Obtener usuario actual desde el token."""
    token = credentials.credentials
    
    usuario_data = get_usuario_from_token(token)
    
    if not usuario_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    usuario = db.query(Usuario).filter(Usuario.id == usuario_data["usuario_id"]).first()
    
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


async def get_current_admin(
    current_user: Usuario = Depends(get_current_user)
) -> Usuario:
    """Verificar que el usuario actual sea administrador."""
    if not current_user.es_admin():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Se requieren permisos de administrador"
        )
    
    return current_user


# ===============================================
# ENDPOINTS (SIN /auth en las rutas)
# ===============================================

@router.post("/login", response_model=LoginResponse)  # ← SIN /auth
async def login(
    request: Request,
    login_data: LoginRequest,
    db: Session = Depends(get_db)
):
    """Iniciar sesión y obtener tokens."""
    usuario = db.query(Usuario).filter(
        Usuario.username == login_data.username.lower()
    ).first()
    
    client_ip = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    
    if not usuario or not verify_password(login_data.password, usuario.password_hash):
        auditoria_service = AuditoriaService(db)
        auditoria_service.registrar_login(
            usuario_id=usuario.id if usuario else None,
            username=login_data.username,
            exitoso=False,
            ip_address=client_ip,
            user_agent=user_agent
        )
        
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos"
        )
    
    if not usuario.activo:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Usuario desactivado"
        )
    
    tokens = generate_tokens(
        usuario_id=usuario.id,
        username=usuario.username,
        rol=usuario.rol
    )
    
    auditoria_service = AuditoriaService(db)
    auditoria_service.registrar_login(
        usuario_id=usuario.id,
        username=usuario.username,
        exitoso=True,
        ip_address=client_ip,
        user_agent=user_agent
    )
    
    return LoginResponse(
        access_token=tokens["access_token"],
        refresh_token=tokens["refresh_token"],
        token_type=tokens["token_type"],
        expires_in=tokens["expires_in"],
        usuario=usuario.to_dict()
    )


@router.post("/refresh", response_model=RefreshTokenResponse)  # ← SIN /auth
async def refresh_token(
    refresh_data: RefreshTokenRequest,
    db: Session = Depends(get_db)
):
    """Renovar token de acceso usando refresh token."""
    payload = verify_token(refresh_data.refresh_token, token_type="refresh")
    
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token inválido o expirado"
        )
    
    usuario_id = payload.get("usuario_id")
    usuario = db.query(Usuario).filter(Usuario.id == usuario_id).first()
    
    if not usuario or not usuario.activo:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario no encontrado o desactivado"
        )
    
    from app.core.security import create_access_token
    
    new_access_token = create_access_token({
        "usuario_id": usuario.id,
        "username": usuario.username,
        "rol": usuario.rol
    })
    
    return RefreshTokenResponse(
        access_token=new_access_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )


@router.post("/logout", response_model=LogoutResponse)  # ← SIN /auth
async def logout(
    request: Request,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Cerrar sesión."""
    client_ip = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    
    auditoria_service = AuditoriaService(db)
    auditoria_service.registrar_logout(
        usuario_id=current_user.id,
        ip_address=client_ip,
        user_agent=user_agent
    )
    
    return LogoutResponse(
        message="Sesión cerrada exitosamente"
    )


@router.get("/me", response_model=UsuarioActual)  # ← SIN /auth
async def get_me(current_user: Usuario = Depends(get_current_user)):
    """Obtener información del usuario actual."""
    return UsuarioActual(
        id=current_user.id,
        username=current_user.username,
        rol=current_user.rol,
        nombre_completo=current_user.nombre_completo,
        email=current_user.email,
        activo=current_user.activo,
        es_admin=current_user.es_admin()
    )


@router.get("/verify")  # ← SIN /auth
async def verify_token_endpoint(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """Verificar si un token es válido."""
    token = credentials.credentials
    usuario_data = get_usuario_from_token(token)
    
    if not usuario_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado"
        )
    
    return {
        "valid": True,
        "usuario_id": usuario_data["usuario_id"],
        "username": usuario_data["username"],
        "rol": usuario_data["rol"]
    }