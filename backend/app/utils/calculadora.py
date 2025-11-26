"""
===============================================
CASINOTRACK PRO - UTILS: CALCULADORA
Funciones de cálculo para recaudos y reportes
===============================================
"""

from typing import Dict, List, Optional
from datetime import date, timedelta


# ===============================================
# CONSTANTES
# ===============================================

MULTIPLICADOR_UTILIDAD = 10  # Diferencia_Incremental × 10


# ===============================================
# CÁLCULOS DE RECAUDO
# ===============================================

def calcular_diferencia(contador_in: int, contador_out: int) -> int:
    """
    Calcular diferencia entre contadores.
    
    Args:
        contador_in: Contador In
        contador_out: Contador Out
    
    Returns:
        Diferencia (In - Out)
    """
    return contador_in - contador_out


def calcular_diferencia_incremental(
    numero_recaudo: int,
    diferencia_actual: int,
    diferencia_anterior: int = 0
) -> int:
    """
    Calcular diferencia incremental según número de recaudo.
    
    Args:
        numero_recaudo: 1, 2 o 3
        diferencia_actual: Diferencia actual (In - Out)
        diferencia_anterior: Diferencia del recaudo anterior
    
    Returns:
        Diferencia incremental
    """
    if numero_recaudo == 1:
        # Recaudo 1: usa la diferencia directa
        return diferencia_actual
    else:
        # Recaudo 2 y 3: usa diferencia incremental
        return diferencia_actual - diferencia_anterior


def calcular_utilidad_bruta(diferencia_incremental: int) -> float:
    """
    Calcular utilidad bruta.
    
    Args:
        diferencia_incremental: Diferencia incremental
    
    Returns:
        Utilidad bruta (Diferencia_Incremental × 10)
    """
    return float(diferencia_incremental * MULTIPLICADOR_UTILIDAD)


def calcular_utilidad_neta(
    utilidad_bruta: float,
    gasto_energia: float = 0.0,
    aplica_gasto: bool = True
) -> float:
    """
    Calcular utilidad neta.
    
    Args:
        utilidad_bruta: Utilidad bruta
        gasto_energia: Valor de GastoEnergia
        aplica_gasto: Si aplica el descuento
    
    Returns:
        Utilidad neta (Bruta - GastoEnergia si aplica)
    """
    if aplica_gasto:
        return utilidad_bruta - gasto_energia
    return utilidad_bruta


def calcular_utilidades_f_j(utilidad_neta: float) -> Dict[str, float]:
    """
    Calcular Utilidad F y Utilidad J (división 50/50).
    
    Args:
        utilidad_neta: Utilidad neta
    
    Returns:
        Diccionario con utilidad_f y utilidad_j
    """
    mitad = utilidad_neta / 2.0
    return {
        "utilidad_f": round(mitad, 2),
        "utilidad_j": round(mitad, 2)
    }


def calcular_utilidades_completas(
    diferencia_incremental: int,
    gasto_energia: float = 0.0,
    aplica_gasto_energia: bool = True
) -> Dict[str, float]:
    """
    Calcular todas las utilidades de un recaudo.
    
    Args:
        diferencia_incremental: Diferencia incremental
        gasto_energia: Valor de GastoEnergia
        aplica_gasto_energia: Si aplica el descuento
    
    Returns:
        Diccionario con todas las utilidades
    """
    # Utilidad bruta
    utilidad_bruta = calcular_utilidad_bruta(diferencia_incremental)
    
    # Utilidad neta
    utilidad_neta = calcular_utilidad_neta(utilidad_bruta, gasto_energia, aplica_gasto_energia)
    
    # Utilidades F y J
    utilidades = calcular_utilidades_f_j(utilidad_neta)
    
    return {
        "utilidad_bruta": round(utilidad_bruta, 2),
        "gasto_energia_aplicado": round(gasto_energia, 2) if aplica_gasto_energia else 0.0,
        "utilidad_neta": round(utilidad_neta, 2),
        "utilidad_f": utilidades["utilidad_f"],
        "utilidad_j": utilidades["utilidad_j"]
    }


# ===============================================
# CÁLCULOS DE REPORTE
# ===============================================

def calcular_subtotal_tabla1(utilidades_f: List[float]) -> float:
    """
    Calcular subtotal de Tabla 1.
    
    Args:
        utilidades_f: Lista de Utilidad_F de cada máquina
    
    Returns:
        Subtotal (suma de todas las utilidades_f)
    """
    return round(sum(utilidades_f), 2)


def calcular_total_tabla1(
    subtotal: float,
    gasto_transporte: float
) -> float:
    """
    Calcular total de Tabla 1 (después de GastoTransporte).
    
    Args:
        subtotal: Subtotal de Tabla 1
        gasto_transporte: Valor de GastoTransporte
    
    Returns:
        Total Tabla 1 (Subtotal - GastoTransporte)
    """
    return round(subtotal - gasto_transporte, 2)


def calcular_total_tabla2(utilidades_f: List[float]) -> float:
    """
    Calcular total de Tabla 2.
    
    Args:
        utilidades_f: Lista de Utilidad_F de las 2 máquinas
    
    Returns:
        Total Tabla 2 (suma de las 2 utilidades_f)
    """
    return round(sum(utilidades_f), 2)


def calcular_total_general(
    subtotal_tabla1: float,
    total_tabla2: float
) -> float:
    """
    Calcular total general del reporte.
    
    IMPORTANTE: Se usa SUBTOTAL_Tabla1, NO Total_Tabla1.
    El GastoTransporte NO afecta el total general.
    
    Args:
        subtotal_tabla1: Subtotal de Tabla 1 (antes de GastoTransporte)
        total_tabla2: Total de Tabla 2
    
    Returns:
        Total general (Subtotal_Tabla1 + Total_Tabla2)
    """
    return round(subtotal_tabla1 + total_tabla2, 2)


def calcular_totales_reporte(
    maquinas_tabla1: List[Dict],
    maquinas_tabla2: List[Dict],
    gasto_transporte: float
) -> Dict[str, float]:
    """
    Calcular todos los totales de un reporte.
    
    Args:
        maquinas_tabla1: Lista de máquinas de Tabla 1 con utilidad_f
        maquinas_tabla2: Lista de máquinas de Tabla 2 con utilidad_f
        gasto_transporte: Valor de GastoTransporte
    
    Returns:
        Diccionario con todos los totales
    """
    # Extraer utilidades_f
    utilidades_f_tabla1 = [m.get("utilidad_f", 0) for m in maquinas_tabla1]
    utilidades_f_tabla2 = [m.get("utilidad_f", 0) for m in maquinas_tabla2]
    
    # Calcular subtotal Tabla 1
    subtotal_tabla1 = calcular_subtotal_tabla1(utilidades_f_tabla1)
    
    # Calcular total Tabla 1 (con GastoTransporte)
    total_tabla1 = calcular_total_tabla1(subtotal_tabla1, gasto_transporte)
    
    # Calcular total Tabla 2
    total_tabla2 = calcular_total_tabla2(utilidades_f_tabla2)
    
    # Calcular total general (usa SUBTOTAL, no total_tabla1)
    total_general = calcular_total_general(subtotal_tabla1, total_tabla2)
    
    return {
        "subtotal_tabla1": subtotal_tabla1,
        "total_tabla1": total_tabla1,
        "total_tabla2": total_tabla2,
        "total_general": total_general
    }


# ===============================================
# ESTADÍSTICAS Y PROMEDIOS
# ===============================================

def calcular_promedio(valores: List[float]) -> float:
    """
    Calcular promedio de una lista de valores.
    
    Args:
        valores: Lista de valores
    
    Returns:
        Promedio
    """
    if not valores:
        return 0.0
    return round(sum(valores) / len(valores), 2)


def calcular_tendencia(valores: List[float]) -> str:
    """
    Calcular tendencia de una serie de valores.
    
    Args:
        valores: Lista de valores ordenados cronológicamente
    
    Returns:
        Tendencia: 'creciente', 'decreciente', 'estable'
    """
    if len(valores) < 2:
        return "estable"
    
    # Calcular pendiente aproximada
    primera_mitad = valores[:len(valores)//2]
    segunda_mitad = valores[len(valores)//2:]
    
    promedio_primera = sum(primera_mitad) / len(primera_mitad)
    promedio_segunda = sum(segunda_mitad) / len(segunda_mitad)
    
    diferencia_porcentual = ((promedio_segunda - promedio_primera) / promedio_primera) * 100
    
    if diferencia_porcentual > 10:
        return "creciente"
    elif diferencia_porcentual < -10:
        return "decreciente"
    else:
        return "estable"


def calcular_porcentaje_cambio(valor_anterior: float, valor_actual: float) -> float:
    """
    Calcular porcentaje de cambio entre dos valores.
    
    Args:
        valor_anterior: Valor anterior
        valor_actual: Valor actual
    
    Returns:
        Porcentaje de cambio
    """
    if valor_anterior == 0:
        return 0.0
    
    cambio = ((valor_actual - valor_anterior) / valor_anterior) * 100
    return round(cambio, 2)


def calcular_varianza(valores: List[float]) -> float:
    """
    Calcular varianza de una lista de valores.
    
    Args:
        valores: Lista de valores
    
    Returns:
        Varianza
    """
    if len(valores) < 2:
        return 0.0
    
    promedio = sum(valores) / len(valores)
    varianza = sum((x - promedio) ** 2 for x in valores) / len(valores)
    
    return round(varianza, 2)


def calcular_desviacion_estandar(valores: List[float]) -> float:
    """
    Calcular desviación estándar de una lista de valores.
    
    Args:
        valores: Lista de valores
    
    Returns:
        Desviación estándar
    """
    import math
    varianza = calcular_varianza(valores)
    return round(math.sqrt(varianza), 2)


# ===============================================
# CÁLCULOS DE RENDIMIENTO
# ===============================================

def calcular_porcentaje_pago(contador_in: int, contador_out: int) -> float:
    """
    Calcular porcentaje de pago de una máquina.
    
    Args:
        contador_in: Contador In
        contador_out: Contador Out
    
    Returns:
        Porcentaje de pago (Out/In × 100)
    """
    if contador_in == 0:
        return 0.0
    
    return round((contador_out / contador_in) * 100, 2)


def calcular_eficiencia(
    utilidad_actual: float,
    utilidad_esperada: float
) -> float:
    """
    Calcular eficiencia de una máquina.
    
    Args:
        utilidad_actual: Utilidad actual
        utilidad_esperada: Utilidad esperada (promedio)
    
    Returns:
        Porcentaje de eficiencia
    """
    if utilidad_esperada == 0:
        return 0.0
    
    return round((utilidad_actual / utilidad_esperada) * 100, 2)


def detectar_bajo_rendimiento(
    utilidad_actual: float,
    promedio_historico: float,
    umbral: float = 0.3
) -> bool:
    """
    Detectar si una máquina tiene bajo rendimiento.
    
    Args:
        utilidad_actual: Utilidad actual
        promedio_historico: Promedio histórico
        umbral: Umbral de alerta (30% por defecto)
    
    Returns:
        True si tiene bajo rendimiento, False si no
    """
    if promedio_historico == 0:
        return False
    
    diferencia_porcentual = (promedio_historico - utilidad_actual) / promedio_historico
    
    return diferencia_porcentual > umbral


# ===============================================
# FORMATEO DE VALORES
# ===============================================

def formatear_moneda(valor: float, simbolo: str = "$") -> str:
    """
    Formatear valor como moneda.
    
    Args:
        valor: Valor a formatear
        simbolo: Símbolo de moneda
    
    Returns:
        Valor formateado
    """
    return f"{simbolo}{valor:,.2f}"


def formatear_porcentaje(valor: float) -> str:
    """
    Formatear valor como porcentaje.
    
    Args:
        valor: Valor a formatear
    
    Returns:
        Valor formateado
    """
    return f"{valor:.2f}%"