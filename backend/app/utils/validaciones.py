"""
===============================================
CASINOTRACK PRO - UTILS: VALIDACIONES
Funciones de validación de datos
===============================================
"""

from datetime import date, datetime
from typing import Optional, Tuple
import re


# ===============================================
# VALIDACIONES DE FECHA
# ===============================================

def es_domingo(fecha: date) -> bool:
    """
    Verificar si una fecha es domingo.
    
    Args:
        fecha: Fecha a verificar
    
    Returns:
        True si es domingo, False si no
    """
    return fecha.weekday() == 6  # 6 = Domingo


def validar_fecha_recaudo(fecha: date) -> Tuple[bool, Optional[str]]:
    """
    Validar fecha de recaudo.
    
    Args:
        fecha: Fecha a validar
    
    Returns:
        Tupla (es_valida, mensaje_error)
    """
    # No puede ser futura
    if fecha > date.today():
        return False, "La fecha no puede ser futura"
    
    # No puede ser muy antigua (más de 1 año)
    fecha_limite = date.today().replace(year=date.today().year - 1)
    if fecha < fecha_limite:
        return False, "La fecha es muy antigua (más de 1 año)"
    
    # Advertir si no es domingo (no es error, solo advertencia)
    if not es_domingo(fecha):
        return True, "⚠️ La fecha no es domingo. Los recaudos normalmente se hacen en domingo."
    
    return True, None


def obtener_proximo_domingo(desde: Optional[date] = None) -> date:
    """
    Obtener la fecha del próximo domingo.
    
    Args:
        desde: Fecha desde la cual buscar (por defecto hoy)
    
    Returns:
        Fecha del próximo domingo
    """
    if desde is None:
        desde = date.today()
    
    dias_hasta_domingo = (6 - desde.weekday()) % 7
    
    if dias_hasta_domingo == 0:
        # Si ya es domingo, retornar el siguiente domingo
        dias_hasta_domingo = 7
    
    from datetime import timedelta
    return desde + timedelta(days=dias_hasta_domingo)


# ===============================================
# VALIDACIONES DE CONTADORES
# ===============================================

def validar_contadores(
    contador_in: int,
    contador_out: int,
    contador_in_anterior: int = 0,
    contador_out_anterior: int = 0
) -> Tuple[bool, Optional[str]]:
    """
    Validar contadores de una máquina.
    
    Args:
        contador_in: Contador In actual
        contador_out: Contador Out actual
        contador_in_anterior: Contador In anterior
        contador_out_anterior: Contador Out anterior
    
    Returns:
        Tupla (es_valido, mensaje_error)
    """
    # No pueden ser negativos
    if contador_in < 0 or contador_out < 0:
        return False, "Los contadores no pueden ser negativos"
    
    # In debe ser mayor que Out
    if contador_in <= contador_out:
        return False, f"El contador In ({contador_in}) debe ser mayor que Out ({contador_out})"
    
    # Los actuales deben ser mayores o iguales a los anteriores
    if contador_in < contador_in_anterior:
        return False, f"El contador In actual ({contador_in}) no puede ser menor al anterior ({contador_in_anterior})"
    
    if contador_out < contador_out_anterior:
        return False, f"El contador Out actual ({contador_out}) no puede ser menor al anterior ({contador_out_anterior})"
    
    return True, None


def validar_diferencia_incremental(
    diferencia_incremental: int,
    diferencia_anterior: Optional[int] = None,
    umbral_bajo: float = 0.1,
    umbral_alto: float = 3.0
) -> Tuple[bool, Optional[str]]:
    """
    Validar diferencia incremental y detectar anomalías.
    
    Args:
        diferencia_incremental: Diferencia incremental actual
        diferencia_anterior: Diferencia del recaudo anterior
        umbral_bajo: Umbral de alerta baja (porcentaje)
        umbral_alto: Umbral de alerta alta (multiplicador)
    
    Returns:
        Tupla (es_valido, mensaje_alerta)
    """
    # Si es negativa, es muy sospechoso
    if diferencia_incremental < 0:
        return True, f"⚠️ ALERTA: Diferencia incremental negativa ({diferencia_incremental}). Verifica los contadores."
    
    # Si no hay referencia anterior, no hay nada que validar
    if diferencia_anterior is None or diferencia_anterior == 0:
        return True, None
    
    # Comparar con recaudo anterior
    if diferencia_incremental < (diferencia_anterior * umbral_bajo):
        return True, f"⚠️ La diferencia incremental ({diferencia_incremental}) es muy baja comparada con el recaudo anterior ({diferencia_anterior})"
    
    if diferencia_incremental > (diferencia_anterior * umbral_alto):
        return True, f"⚠️ La diferencia incremental ({diferencia_incremental}) es muy alta comparada con el recaudo anterior ({diferencia_anterior})"
    
    return True, None


# ===============================================
# VALIDACIONES DE USUARIO
# ===============================================

def validar_username(username: str) -> Tuple[bool, Optional[str]]:
    """
    Validar formato de username.
    
    Args:
        username: Username a validar
    
    Returns:
        Tupla (es_valido, mensaje_error)
    """
    if len(username) < 3:
        return False, "El username debe tener al menos 3 caracteres"
    
    if len(username) > 50:
        return False, "El username no puede tener más de 50 caracteres"
    
    # Solo letras, números, guiones y guiones bajos
    if not re.match(r'^[a-zA-Z0-9_-]+$', username):
        return False, "El username solo puede contener letras, números, guiones y guiones bajos"
    
    return True, None


def validar_password(password: str, min_length: int = 6) -> Tuple[bool, Optional[str]]:
    """
    Validar fortaleza de password.
    
    Args:
        password: Password a validar
        min_length: Longitud mínima
    
    Returns:
        Tupla (es_valido, mensaje_error)
    """
    if len(password) < min_length:
        return False, f"La contraseña debe tener al menos {min_length} caracteres"
    
    # Opcional: Validaciones más estrictas
    # if not any(c.isupper() for c in password):
    #     return False, "La contraseña debe contener al menos una mayúscula"
    
    # if not any(c.isdigit() for c in password):
    #     return False, "La contraseña debe contener al menos un número"
    
    return True, None


def validar_email(email: str) -> Tuple[bool, Optional[str]]:
    """
    Validar formato de email.
    
    Args:
        email: Email a validar
    
    Returns:
        Tupla (es_valido, mensaje_error)
    """
    # Regex simple para email
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    
    if not re.match(pattern, email):
        return False, "Formato de email no válido"
    
    return True, None


# ===============================================
# VALIDACIONES DE CONFIGURACIÓN
# ===============================================

def validar_valor_configuracion(
    nombre: str,
    valor: float,
    min_valor: float = 0,
    max_valor: float = 10000000
) -> Tuple[bool, Optional[str]]:
    """
    Validar valor de configuración.
    
    Args:
        nombre: Nombre de la configuración
        valor: Valor a validar
        min_valor: Valor mínimo permitido
        max_valor: Valor máximo permitido
    
    Returns:
        Tupla (es_valido, mensaje_error)
    """
    if valor < min_valor:
        return False, f"El valor de {nombre} no puede ser menor a {min_valor}"
    
    if valor > max_valor:
        return False, f"El valor de {nombre} no puede ser mayor a {max_valor}"
    
    # Validaciones específicas según el tipo
    if nombre == "GastoEnergia":
        if valor < 1000:
            return True, "⚠️ El valor de GastoEnergia parece muy bajo. Verifica que sea correcto."
        if valor > 1000000:
            return True, "⚠️ El valor de GastoEnergia parece muy alto. Verifica que sea correcto."
    
    if nombre == "GastoTransporte":
        if valor < 1000:
            return True, "⚠️ El valor de GastoTransporte parece muy bajo. Verifica que sea correcto."
        if valor > 1000000:
            return True, "⚠️ El valor de GastoTransporte parece muy alto. Verifica que sea correcto."
    
    return True, None


# ===============================================
# VALIDACIONES DE REPORTE
# ===============================================

def validar_seleccion_maquinas_tabla2(
    maquinas_ids: list,
    total_maquinas: int
) -> Tuple[bool, Optional[str]]:
    """
    Validar selección de máquinas para Tabla 2.
    
    Args:
        maquinas_ids: Lista de IDs de máquinas seleccionadas
        total_maquinas: Total de máquinas disponibles
    
    Returns:
        Tupla (es_valido, mensaje_error)
    """
    # Debe ser exactamente 2
    if len(maquinas_ids) != 2:
        return False, f"Debe seleccionar exactamente 2 máquinas para Tabla 2 (seleccionadas: {len(maquinas_ids)})"
    
    # Deben ser diferentes
    if len(set(maquinas_ids)) != 2:
        return False, "Las 2 máquinas deben ser diferentes"
    
    # Debe quedar al menos 1 máquina para Tabla 1
    if total_maquinas - 2 < 1:
        return False, "Debe haber al menos 1 máquina en Tabla 1"
    
    return True, None


# ===============================================
# VALIDACIONES GENERALES
# ===============================================

def validar_id_positivo(id_valor: int, nombre_campo: str = "ID") -> Tuple[bool, Optional[str]]:
    """
    Validar que un ID sea positivo.
    
    Args:
        id_valor: Valor del ID
        nombre_campo: Nombre del campo
    
    Returns:
        Tupla (es_valido, mensaje_error)
    """
    if id_valor <= 0:
        return False, f"{nombre_campo} debe ser un número positivo"
    
    return True, None


def validar_rango_fechas(
    fecha_desde: Optional[date],
    fecha_hasta: Optional[date]
) -> Tuple[bool, Optional[str]]:
    """
    Validar rango de fechas.
    
    Args:
        fecha_desde: Fecha desde
        fecha_hasta: Fecha hasta
    
    Returns:
        Tupla (es_valido, mensaje_error)
    """
    if fecha_desde and fecha_hasta:
        if fecha_desde > fecha_hasta:
            return False, "La fecha 'desde' no puede ser mayor que la fecha 'hasta'"
    
    if fecha_desde and fecha_desde > date.today():
        return False, "La fecha 'desde' no puede ser futura"
    
    if fecha_hasta and fecha_hasta > date.today():
        return False, "La fecha 'hasta' no puede ser futura"
    
    return True, None


def sanitizar_texto(texto: str, max_length: Optional[int] = None) -> str:
    """
    Sanitizar texto eliminando caracteres peligrosos.
    
    Args:
        texto: Texto a sanitizar
        max_length: Longitud máxima
    
    Returns:
        Texto sanitizado
    """
    # Eliminar espacios en blanco al inicio y final
    texto = texto.strip()
    
    # Eliminar caracteres de control
    texto = ''.join(char for char in texto if ord(char) >= 32 or char == '\n')
    
    # Truncar si es necesario
    if max_length and len(texto) > max_length:
        texto = texto[:max_length]
    
    return texto