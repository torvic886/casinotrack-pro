"""
===============================================
CASINOTRACK PRO - ROUTES: USUARIOS
Endpoints de gestión de usuarios
===============================================
"""

from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.usuario import Usuario
from app.schemas.usuario import (
    UsuarioCreate, UsuarioUpdate, UsuarioCambiarPassword,
    UsuarioResponse, UsuarioListado
)
from app.core.security import hash_password, verify_password
from app.services.auditoria_service import AuditoriaService
from app.api.routes.auth import get_current_user, get_current_admin

router = APIRouter(tags=["Usuarios"])


# ===============================================
# ENDPOINTS
# ===============================================

@router.get("/", response_model=List[UsuarioListado])
async def listar_usuarios(
    skip: int = 0,
    limit: int = 100,
    activo: bool = None,
    current_user: Usuario = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Listar todos los usuarios (solo admin).
    
    Args:
        skip: Registros a saltar
        limit: Límite de registros
        activo: Filtrar por estado activo
        current_user: Usuario actual (admin)
        db: Sesión de base de datos
    
    Returns:
        Lista de usuarios
    """
    query = db.query(Usuario)
    
    if activo is not None:
        query = query.filter(Usuario.activo == activo)
    
    usuarios = query.offset(skip).limit(limit).all()
    
    return usuarios


@router.get("/{usuario_id}", response_model=UsuarioResponse)
async def obtener_usuario(
    usuario_id: int,
    current_user: Usuario = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Obtener un usuario por ID (solo admin).
    
    Args:
        usuario_id: ID del usuario
        current_user: Usuario actual (admin)
        db: Sesión de base de datos
    
    Returns:
        Usuario
    """
    usuario = db.query(Usuario).filter(Usuario.id == usuario_id).first()
    
    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Usuario con ID {usuario_id} no encontrado"
        )
    
    return usuario


@router.post("/", response_model=UsuarioResponse, status_code=status.HTTP_201_CREATED)
async def crear_usuario(
    request: Request,
    usuario_data: UsuarioCreate,
    current_user: Usuario = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Crear un nuevo usuario (solo admin).
    
    Args:
        request: Request de FastAPI
        usuario_data: Datos del usuario
        current_user: Usuario actual (admin)
        db: Sesión de base de datos
    
    Returns:
        Usuario creado
    """
    # Verificar que no exista el username
    usuario_existente = db.query(Usuario).filter(
        Usuario.username == usuario_data.username.lower()
    ).first()
    
    if usuario_existente:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"El username '{usuario_data.username}' ya está en uso"
        )
    
    # Verificar email si se proporciona
    if usuario_data.email:
        email_existente = db.query(Usuario).filter(
            Usuario.email == usuario_data.email
        ).first()
        
        if email_existente:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"El email '{usuario_data.email}' ya está en uso"
            )
    
    # Crear usuario
    nuevo_usuario = Usuario(
        username=usuario_data.username.lower(),
        password_hash=hash_password(usuario_data.password),
        rol=usuario_data.rol,
        nombre_completo=usuario_data.nombre_completo,
        email=usuario_data.email
    )
    
    db.add(nuevo_usuario)
    db.commit()
    db.refresh(nuevo_usuario)
    
    # Registrar en auditoría
    auditoria_service = AuditoriaService(db)
    auditoria_service.registrar_accion(
        accion="crear_usuario",
        usuario_id=current_user.id,
        tabla_afectada="usuarios",
        registro_afectado_id=nuevo_usuario.id,
        datos_nuevos={"username": nuevo_usuario.username, "rol": nuevo_usuario.rol},
        ip_address=request.client.host if request.client else None
    )
    
    return nuevo_usuario


@router.put("/{usuario_id}", response_model=UsuarioResponse)
async def actualizar_usuario(
    request: Request,
    usuario_id: int,
    usuario_data: UsuarioUpdate,
    current_user: Usuario = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Actualizar un usuario (solo admin).
    
    Args:
        request: Request de FastAPI
        usuario_id: ID del usuario
        usuario_data: Datos a actualizar
        current_user: Usuario actual (admin)
        db: Sesión de base de datos
    
    Returns:
        Usuario actualizado
    """
    usuario = db.query(Usuario).filter(Usuario.id == usuario_id).first()
    
    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Usuario con ID {usuario_id} no encontrado"
        )
    
    # Guardar datos anteriores
    datos_anteriores = usuario.to_dict()
    
    # Actualizar campos
    if usuario_data.email is not None:
        usuario.email = usuario_data.email
    
    if usuario_data.nombre_completo is not None:
        usuario.nombre_completo = usuario_data.nombre_completo
    
    if usuario_data.rol is not None:
        usuario.rol = usuario_data.rol
    
    if usuario_data.activo is not None:
        usuario.activo = usuario_data.activo
    
    db.commit()
    db.refresh(usuario)
    
    # Registrar en auditoría
    auditoria_service = AuditoriaService(db)
    auditoria_service.registrar_accion(
        accion="editar_usuario",
        usuario_id=current_user.id,
        tabla_afectada="usuarios",
        registro_afectado_id=usuario.id,
        datos_anteriores=datos_anteriores,
        datos_nuevos=usuario.to_dict(),
        ip_address=request.client.host if request.client else None
    )
    
    return usuario


@router.delete("/{usuario_id}", status_code=status.HTTP_204_NO_CONTENT)
async def eliminar_usuario(
    request: Request,
    usuario_id: int,
    current_user: Usuario = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Desactivar un usuario (no se elimina físicamente, solo admin).
    
    Args:
        request: Request de FastAPI
        usuario_id: ID del usuario
        current_user: Usuario actual (admin)
        db: Sesión de base de datos
    """
    usuario = db.query(Usuario).filter(Usuario.id == usuario_id).first()
    
    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Usuario con ID {usuario_id} no encontrado"
        )
    
    # No permitir eliminar el propio usuario
    if usuario.id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No puedes desactivar tu propio usuario"
        )
    
    # Desactivar usuario
    usuario.activo = False
    db.commit()
    
    # Registrar en auditoría
    auditoria_service = AuditoriaService(db)
    auditoria_service.registrar_accion(
        accion="eliminar_usuario",
        usuario_id=current_user.id,
        tabla_afectada="usuarios",
        registro_afectado_id=usuario.id,
        datos_anteriores={"activo": True},
        datos_nuevos={"activo": False},
        ip_address=request.client.host if request.client else None
    )


@router.post("/cambiar-password")
async def cambiar_password(
    request: Request,
    password_data: UsuarioCambiarPassword,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Cambiar contraseña del usuario actual.
    
    Args:
        request: Request de FastAPI
        password_data: Datos de contraseñas
        current_user: Usuario actual
        db: Sesión de base de datos
    
    Returns:
        Confirmación
    """
    # Verificar contraseña actual
    if not verify_password(password_data.password_actual, current_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La contraseña actual es incorrecta"
        )
    
    # Actualizar contraseña
    current_user.password_hash = hash_password(password_data.password_nueva)
    db.commit()
    
    # Registrar en auditoría
    auditoria_service = AuditoriaService(db)
    auditoria_service.registrar_accion(
        accion="cambiar_password",
        usuario_id=current_user.id,
        tabla_afectada="usuarios",
        registro_afectado_id=current_user.id,
        ip_address=request.client.host if request.client else None
    )
    
    return {"message": "Contraseña cambiada exitosamente"}