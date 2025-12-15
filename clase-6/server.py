# ============================================================
# Servidor MCP (Model Context Protocol)
# 
# Este archivo implementa un servidor MCP que expone:
# - Herramientas (Tools): Funciones que pueden ser llamadas por clientes
# - Recursos (Resources): Datos que pueden ser leídos por clientes
#
# El servidor se comunica via stdin/stdout usando el protocolo MCP,
# permitiendo que cualquier cliente MCP (como un LLM) use sus capacidades.
# ============================================================

# --- Importaciones ---
# FastMCP: Framework simplificado para crear servidores MCP
# Proporciona decoradores para definir herramientas y recursos fácilmente
from mcp.server.fastmcp import FastMCP

# --- Inicialización del servidor ---
# Crear instancia del servidor MCP con nombre "DEMO"
# Este nombre identifica al servidor en las conexiones
mcp = FastMCP("DEMO")


# ============================================================
# HERRAMIENTAS (TOOLS)
# ============================================================
# Las herramientas son funciones que el servidor expone para ser ejecutadas
# por clientes. El decorador @mcp.tool() las registra automáticamente.
#
# Cada herramienta debe tener:
# - Tipos de parámetros (para generar el schema automáticamente)
# - Un docstring que describe qué hace (el LLM usa esto para decidir cuándo usarla)
# ============================================================

@mcp.tool()
def add(a: int, b: int) -> int:
    """
    Suma dos números enteros.
    
    Args:
        a: Primer número a sumar
        b: Segundo número a sumar
    
    Returns:
        La suma de a + b
    """
    return a + b


@mcp.tool()
def subtract(a: int, b: int) -> int:
    """
    Resta dos números enteros.
    
    Args:
        a: Número del cual restar (minuendo)
        b: Número a restar (sustraendo)
    
    Returns:
        La diferencia a - b
    """
    return a - b


@mcp.tool()
def multiply(a: int, b: int) -> int:
    """
    Multiplica dos números enteros.
    
    Args:
        a: Primer factor
        b: Segundo factor
    
    Returns:
        El producto a * b
    """
    return a * b


@mcp.tool()
def divide(a: int, b: int) -> float:
    """
    Divide dos números enteros.
    
    Args:
        a: Dividendo (número a dividir)
        b: Divisor (número por el cual dividir)
    
    Returns:
        El cociente a / b como número decimal
    
    Raises:
        ValueError: Si b es cero (división por cero no permitida)
    """
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b


# ============================================================
# RECURSOS (RESOURCES)
# ============================================================
# Los recursos son datos que el servidor expone para ser leídos.
# A diferencia de las herramientas, los recursos son principalmente
# para obtener información, no para ejecutar acciones.
#
# Los recursos pueden ser:
# - Estáticos: URI fija (ej: "config://settings")
# - Dinámicos (Templates): URI con parámetros (ej: "greeting://{name}")
# ============================================================

@mcp.resource('greeting://{name}')
def get_greeting(name: str) -> str:
    """
    Genera un saludo personalizado.
    
    Este es un recurso dinámico (template) que acepta un parámetro {name}
    en la URI. Por ejemplo: greeting://Jose -> "Hello Jose"
    
    Args:
        name: Nombre de la persona a saludar
    
    Returns:
        Saludo personalizado
    """
    return f"Hello {name}"


# ============================================================
# NOTA: El servidor se inicia automáticamente cuando se ejecuta con:
# mcp run server.py
#
# El comando 'mcp run' maneja:
# - La configuración de stdin/stdout para comunicación
# - El loop de eventos para procesar mensajes
# - La serialización/deserialización del protocolo MCP
# ============================================================
