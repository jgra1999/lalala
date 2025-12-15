from starlette.applications import Starlette
from starlette.routing import Mount, Host
from mcp.server.fastmcp import FastMCP

# Crear instancia del servidor MCP
mcp = FastMCP("SSE Test")


# Crear la aplicación ASGI con Starlette
# Monta el servidor MCP en la ruta raíz usando SSE (Server-Sent Events)
app = Starlette(routes=[Mount("/", app=mcp.sse_app())])


# Registrar la herramienta con el decorador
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
