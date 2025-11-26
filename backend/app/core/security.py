"""
===============================================
CASINOTRACK PRO - CORE: SEGURIDAD
Funciones de autenticación, JWT y hashing
===============================================
"""

from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from jose import JWTError, jwt
from passlib.context import CryptContext
import secrets

from config import settings

# ===============================================
# CONFIGURACIÓN DE BCRYPT
# ===============================================

# Context para hashing de passwords con bcrypt
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# ===============================================
# FUNCIONES DE PASSWORD
# ===============================================

def hash_password(password: str) -> str:
    """
    Hashear password con bcrypt.
    
    Args:
        password: Password en texto plano
    
    Returns:
        Password hasheado
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verificar que un password coincida con su hash.
    
    Args:
        plain_password: Password en texto plano
        hashed_password: Password hasheado
    
    Returns:
        True si coinciden, False si no
    """
    return pwd_context.verify(plain_password, hashed_password)


def generate_random_password(length: int = 12) -> str:
    """
    Generar password aleatorio seguro.
    
    Args:
        length: Longitud del password
    
    Returns:
        Password aleatorio
    """
    return secrets.token_urlsafe(length)


# ===============================================
# FUNCIONES DE JWT
# ===============================================

def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    """
    Crear token JWT de acceso.
    
    Args:
        data: Datos a incluir en el token (usuario_id, username, rol)
        expires_delta: Tiempo de expiración personalizado
    
    Returns:
        Token JWT
    """
    to_encode = data.copy()
    
    # Establecer tiempo de expiración
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    to_encode.update({"type": "access"})
    
    # Crear token
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )
    
    return encoded_jwt


def create_refresh_token(data: Dict[str, Any]) -> str:
    """
    Crear token JWT de refresh (larga duración).
    
    Args:
        data: Datos a incluir en el token
    
    Returns:
        Token JWT de refresh
    """
    to_encode = data.copy()
    
    # Expiración de 7 días para refresh token
    expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    
    to_encode.update({"exp": expire})
    to_encode.update({"type": "refresh"})
    
    # Crear token
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )
    
    return encoded_jwt


def decode_token(token: str) -> Optional[Dict[str, Any]]:
    """
    Decodificar y validar token JWT.
    
    Args:
        token: Token JWT
    
    Returns:
        Datos del token si es válido, None si no
    """
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        return payload
    except JWTError:
        return None


def verify_token(token: str, token_type: str = "access") -> Optional[Dict[str, Any]]:
    """
    Verificar token y su tipo.
    
    Args:
        token: Token JWT
        token_type: Tipo esperado (access o refresh)
    
    Returns:
        Datos del token si es válido, None si no
    """
    payload = decode_token(token)
    
    if payload is None:
        return None
    
    # Verificar tipo de token
    if payload.get("type") != token_type:
        return None
    
    return payload


def get_usuario_from_token(token: str) -> Optional[Dict[str, Any]]:
    """
    Extraer información del usuario desde el token.
    
    Args:
        token: Token JWT
    
    Returns:
        Diccionario con info del usuario o None
    """
    payload = verify_token(token, "access")
    
    if payload is None:
        return None
    
    return {
        "usuario_id": payload.get("usuario_id"),
        "username": payload.get("username"),
        "rol": payload.get("rol"),
        "exp": payload.get("exp")
    }


# ===============================================
# FUNCIONES DE VALIDACIÓN
# ===============================================

def is_admin(token: str) -> bool:
    """
    Verificar si el token pertenece a un administrador.
    
    Args:
        token: Token JWT
    
    Returns:
        True si es admin, False si no
    """
    usuario = get_usuario_from_token(token)
    
    if usuario is None:
        return False
    
    return usuario.get("rol") == "admin"


def is_token_expired(token: str) -> bool:
    """
    Verificar si un token ha expirado.
    
    Args:
        token: Token JWT
    
    Returns:
        True si expiró, False si sigue válido
    """
    payload = decode_token(token)
    
    if payload is None:
        return True
    
    exp_timestamp = payload.get("exp")
    
    if exp_timestamp is None:
        return True
    
    exp_datetime = datetime.fromtimestamp(exp_timestamp)
    
    return datetime.utcnow() > exp_datetime


# ===============================================
# FUNCIONES DE GENERACIÓN DE TOKENS
# ===============================================

def generate_tokens(usuario_id: int, username: str, rol: str) -> Dict[str, str]:
    """
    Generar access token y refresh token para un usuario.
    
    Args:
        usuario_id: ID del usuario
        username: Username
        rol: Rol del usuario
    
    Returns:
        Diccionario con ambos tokens
    """
    token_data = {
        "usuario_id": usuario_id,
        "username": username,
        "rol": rol
    }
    
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60  # En segundos
    }


# ===============================================
# FUNCIONES DE SEGURIDAD ADICIONALES
# ===============================================

def generate_verification_code(length: int = 6) -> str:
    """
    Generar código de verificación numérico.
    
    Args:
        length: Longitud del código
    
    Returns:
        Código numérico
    """
    return ''.join([str(secrets.randbelow(10)) for _ in range(length)])


def generate_api_key() -> str:
    """
    Generar API key segura.
    
    Returns:
        API key
    """
    return secrets.token_urlsafe(32)