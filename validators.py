"""
Módulo de validaciones de datos para la aplicación financiera
"""
from datetime import datetime
import re


def validar_monto(monto):
    """
    Válida que el monto sea un número positivo
    
    Args:
        monto: Valor a validar (puede ser string o número)
    
    Returns:
        tuple: (es_valido: bool, valor: float, mensaje_error: str)
    """
    try:
        valor = float(monto)
        if valor <= 0:
            return False, None, "El monto debe ser mayor a 0"
        if valor > 999999999:
            return False, None, "El monto es demasiado grande"
        return True, valor, None
    except (ValueError, TypeError):
        return False, None, "El monto debe ser un número válido"


def validar_fecha(fecha, formato="%Y-%m-%d"):
    """
    Valida que la fecha tenga el formato correcto
    
    Args:
        fecha: Fecha a validar (string o datetime)
        formato: Formato esperado (default: YYYY-MM-DD)
    
    Returns:
        tuple: (es_valido: bool, fecha_datetime: datetime, mensaje_error: str)
    """
    if isinstance(fecha, datetime):
        return True, fecha, None
    
    if not isinstance(fecha, str):
        return False, None, "La fecha debe ser una cadena de texto"
    
    try:
        fecha_obj = datetime.strptime(fecha, formato)
        # Validar que la fecha esté en un rango razonable
        fecha_min = datetime(2000, 1, 1)
        fecha_max = datetime(2100, 12, 31)
        if fecha_obj < fecha_min or fecha_obj > fecha_max:
            return False, None, "La fecha debe estar entre 2000 y 2100"
        return True, fecha_obj, None
    except ValueError:
        return False, None, f"La fecha debe tener formato {formato}"


def validar_mes_año(mes_año):
    """
    Valida que el mes-año tenga formato YYYY-MM
    
    Args:
        mes_año: Mes-año a validar (string)
    
    Returns:
        tuple: (es_valido: bool, mensaje_error: str)
    """
    if not isinstance(mes_año, str):
        return False, "El mes-año debe ser una cadena de texto"
    
    if len(mes_año) != 7:
        return False, "El mes-año debe tener formato YYYY-MM"
    
    patron = r'^\d{4}-\d{2}$'
    if not re.match(patron, mes_año):
        return False, "El mes-año debe tener formato YYYY-MM (ej: 2024-12)"
    
    try:
        año, mes = mes_año.split('-')
        año_int = int(año)
        mes_int = int(mes)
        
        if año_int < 2000 or año_int > 2100:
            return False, "El año debe estar entre 2000 y 2100"
        if mes_int < 1 or mes_int > 12:
            return False, "El mes debe estar entre 1 y 12"
        
        return True, None
    except ValueError:
        return False, "El mes-año contiene valores no numéricos"


def validar_fecha_completa(fecha):
    """
    Valida que la fecha tenga formato YYYY-MM-DD o YYYY-MM
    
    Args:
        fecha: Fecha a validar (string)
    
    Returns:
        tuple: (es_valido: bool, mensaje_error: str)
    """
    if not isinstance(fecha, str):
        return False, "La fecha debe ser una cadena de texto"
    
    # Validar formato YYYY-MM-DD
    if len(fecha) == 10:
        return validar_fecha(fecha, "%Y-%m-%d")[0], validar_fecha(fecha, "%Y-%m-%d")[2]
    
    # Validar formato YYYY-MM
    if len(fecha) == 7:
        return validar_mes_año(fecha)
    
    return False, "La fecha debe tener formato YYYY-MM-DD o YYYY-MM"


def validar_tipo_transaccion(tipo):
    """
    Valida que el tipo de transacción sea válido
    
    Args:
        tipo: Tipo de transacción a validar
    
    Returns:
        tuple: (es_valido: bool, mensaje_error: str)
    """
    tipos_validos = ["ingreso", "gasto"]
    if tipo not in tipos_validos:
        return False, f"El tipo debe ser uno de: {', '.join(tipos_validos)}"
    return True, None


def validar_categoria_nombre(nombre):
    """
    Valida que el nombre de categoría sea válido
    
    Args:
        nombre: Nombre de categoría a validar
    
    Returns:
        tuple: (es_valido: bool, mensaje_error: str)
    """
    if not nombre or not nombre.strip():
        return False, "El nombre de la categoría es requerido"
    
    if len(nombre.strip()) < 2:
        return False, "El nombre debe tener al menos 2 caracteres"
    
    if len(nombre.strip()) > 50:
        return False, "El nombre no puede tener más de 50 caracteres"
    
    # Validar que no contenga caracteres especiales peligrosos
    if re.search(r'[<>"\']', nombre):
        return False, "El nombre no puede contener caracteres especiales"
    
    return True, None


def validar_descripcion(descripcion, max_length=200):
    """
    Valida que la descripción sea válida
    
    Args:
        descripcion: Descripción a validar
        max_length: Longitud máxima permitida
    
    Returns:
        tuple: (es_valido: bool, mensaje_error: str)
    """
    if descripcion is None:
        return True, None  # La descripción es opcional
    
    if not isinstance(descripcion, str):
        return False, "La descripción debe ser una cadena de texto"
    
    if len(descripcion) > max_length:
        return False, f"La descripción no puede tener más de {max_length} caracteres"
    
    return True, None


def validar_limite_presupuesto(limite):
    """
    Valida que el límite del presupuesto sea válido
    
    Args:
        limite: Límite a validar
    
    Returns:
        tuple: (es_valido: bool, valor: float, mensaje_error: str)
    """
    return validar_monto(limite)


def limpiar_texto_numerico(texto):
    """
    Limpia un texto para que solo contenga números y un punto decimal
    
    Args:
        texto: Texto a limpiar
    
    Returns:
        str: Texto limpio
    """
    if not texto:
        return ""
    
    # Remover caracteres no numéricos excepto un punto
    texto_limpio = ''.join(c for c in str(texto) if c.isdigit() or c == '.')
    
    # Asegurar solo un punto
    if texto_limpio.count('.') > 1:
        partes = texto_limpio.split('.')
        texto_limpio = partes[0] + '.' + ''.join(partes[1:])
    
    return texto_limpio

