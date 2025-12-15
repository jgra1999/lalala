# ============================================================
# Cliente MCP (Model Context Protocol)
# Este archivo implementa un cliente que se conecta a un servidor MCP
# ============================================================

# --- Importaciones ---
# ClientSession: Maneja la sesión de comunicación con el servidor MCP
# StdioServerParameters: Configuración para conectarse via entrada/salida estándar
# types: Tipos de datos del protocolo MCP (para uso futuro)
from mcp import ClientSession, StdioServerParameters, types

# stdio_client: Cliente que lanza el servidor y proporciona streams de comunicación
from mcp.client.stdio import stdio_client

# --- Configuración del servidor ---
# Define cómo iniciar y conectarse al servidor MCP
server_params = StdioServerParameters(
    command="mcp",              # Comando a ejecutar
    args=['run', 'server.py'],  # Argumentos: ejecutar el archivo server.py
    env=None                    # Variables de entorno (None = heredar del sistema)
)

# --- Función principal asíncrona ---
async def run():
    # Paso 1: Iniciar el servidor MCP como subproceso
    # stdio_client lanza el servidor y retorna streams (read, write) para comunicación
    async with stdio_client(server_params) as (read, write):
        
        # Paso 2: Crear una sesión de cliente MCP usando los streams
        async with ClientSession(read, write) as session:
            
            # Paso 3: Inicializar la conexión (handshake del protocolo MCP)
            # Esto establece la comunicación formal entre cliente y servidor
            await session.initialize()
            
            # --- Listar recursos estáticos ---
            resources_result = await session.list_resources()
            print("Listing Resources")
            for resource in resources_result.resources:
                print("  Resource: ", resource.name, "-", resource.uri)
            
            # --- Listar plantillas de recursos (templates con parámetros) ---
            templates_result = await session.list_resource_templates()
            print("Listing Resource Templates")
            for template in templates_result.resourceTemplates:
                print("  Template: ", template.name, "-", template.uriTemplate)
            
            # --- Listar herramientas disponibles ---
            tools_result = await session.list_tools()
            print("Listing Tools")
            for tool in tools_result.tools:
                print(" Tool: ", tool.name)

            # --- Leer un recurso específico ---
            print('Reading Resource')
            content, mime_type = await session.read_resource('greeting://Jose')

            # --- Llamar a una herramienta ---
            print("Calling Tool")
            result = await session.call_tool("add", {"a": 1, "b": 2})
            print(" Result: ", result.content)

# --- Punto de entrada ---
# Solo se ejecuta cuando corremos este archivo directamente (no cuando se importa)
if __name__ == "__main__":
    import asyncio  # Módulo para ejecutar código asíncrono

    # Ejecuta la función run() en el loop de eventos de asyncio
    asyncio.run(run())