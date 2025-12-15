# ============================================================
# Servidor MCP con Streamable HTTP Transport
# 
# Este servidor implementa el transporte "Streamable HTTP" que reemplaza
# al transporte HTTP+SSE deprecado (desde protocol version 2024-11-05).
# 
# Referencia: https://modelcontextprotocol.io/docs/concepts/transports#streamable-http
# ============================================================

from mcp.server.fastmcp import FastMCP

# ============================================================
# Configuración del servidor MCP
# ============================================================
# FastMCP maneja internamente la configuración del servidor HTTP
# - name: Nombre identificador del servidor
# - host: Dirección IP donde escuchar (0.0.0.0 = todas las interfaces)
# - port: Puerto donde escuchar

mcp = FastMCP(
    name="Calculator Streamable HTTP",
    host="0.0.0.0",  # Escuchar en todas las interfaces
    port=8050,       # Puerto del servidor
)


# ============================================================
# HERRAMIENTAS (TOOLS)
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
        a: Minuendo
        b: Sustraendo
    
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
        a: Dividendo
        b: Divisor
    
    Returns:
        El cociente a / b
    
    Raises:
        ValueError: Si b es cero
    """
    if b == 0:
        raise ValueError("No se puede dividir por cero")
    return a / b


# ============================================================
# RECURSOS (RESOURCES)
# ============================================================

@mcp.resource("greeting://{name}/{last_name}")
def get_greeting(name: str, last_name: str) -> str:
    """
    Retorna un saludo personalizado.
    
    Args:
        name: Nombre de la persona
        last_name: Apellido de la persona
    
    Returns:
        Saludo personalizado
    """
    return f"¡Hola, {name} {last_name}!"


# ============================================================
# Exponer la app ASGI para uvicorn
# ============================================================
# Esto permite ejecutar con: uvicorn server_streamable_http:app --port 8050

app = mcp.streamable_http_app()


# ============================================================
# Ejecutar el servidor
# ============================================================
# 
# OPCIÓN 1 - Con Python directamente:
#   python server_streamable_http.py
#
# OPCIÓN 2 - Con Uvicorn:
#   uvicorn server_streamable_http:app --host 0.0.0.0 --port 8050 --reload
#
# El servidor estará disponible en:
# http://localhost:8050/mcp (endpoint MCP)
#
# Transportes disponibles:
# - "streamable-http": HTTP con soporte SSE (recomendado)
# - "sse": Server-Sent Events (deprecado)
# - "stdio": Entrada/salida estándar
# ============================================================

if __name__ == "__main__":
    print("🚀 Iniciando servidor MCP con Streamable HTTP...")
    print("📍 Endpoint: http://localhost:8050/mcp")
    mcp.run(transport="streamable-http")
