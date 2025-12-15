# ============================================================
# Cliente MCP (Model Context Protocol) con Azure OpenAI
# 
# Este archivo implementa un cliente que:
# 1. Se conecta a un servidor MCP local
# 2. Descubre las herramientas disponibles en el servidor
# 3. Envía un prompt al LLM de Azure OpenAI
# 4. El LLM decide qué herramientas usar y con qué argumentos
# 5. Ejecuta las herramientas en el servidor MCP
# ============================================================

# --- Importaciones ---
import json                                        # Para parsear JSON (argumentos de herramientas)
from azure.core.credentials import AzureKeyCredential  # Credenciales para Azure
from azure.ai.inference import ChatCompletionsClient   # Cliente para Azure OpenAI
import os                                          # Para acceder a variables de entorno
from dotenv import load_dotenv                     # Para cargar variables desde .env

# Cargar variables de entorno desde el archivo .env
# Esto permite mantener las credenciales fuera del código
load_dotenv()

# --- Importaciones de MCP ---
# ClientSession: Maneja la sesión de comunicación con el servidor MCP
# StdioServerParameters: Configuración para conectarse via entrada/salida estándar
# types: Tipos de datos del protocolo MCP (para uso futuro)
from mcp import ClientSession, StdioServerParameters, types

# stdio_client: Cliente que lanza el servidor como subproceso
# y proporciona streams (read, write) para la comunicación bidireccional
from mcp.client.stdio import stdio_client

# --- Configuración del servidor MCP ---
# Define cómo iniciar y conectarse al servidor MCP
# El cliente lanzará el servidor como un subproceso
server_params = StdioServerParameters(
    command="mcp",              # Comando base (CLI de MCP)
    args=['run', 'server.py'],  # Argumentos: ejecutar el archivo server.py
    env=None                    # Variables de entorno (None = heredar del sistema)
)


def convert_to_llm_tool(tool):
    """
    Convierte una herramienta MCP al formato esperado por Azure OpenAI.
    
    El protocolo MCP tiene su propio formato para describir herramientas,
    pero Azure OpenAI espera el formato de "function calling" de OpenAI.
    Esta función hace esa traducción.
    
    Args:
        tool: Objeto de herramienta MCP con name, description e inputSchema
        
    Returns:
        dict: Schema de herramienta en formato OpenAI function calling
    """
    tool_schema = {
        "type": "function",
        "function": {
            "name": tool.name,                              # Nombre de la función
            "description": tool.description,                # Descripción para el LLM
            "parameters": {
                "type": "object",
                "properties": tool.inputSchema["properties"],  # Parámetros de la función
                "required": tool.inputSchema.get("required", [])  # Parámetros obligatorios
            }
        }
    }
    return tool_schema


def call_llm(prompt, functions):
    """
    Envía un prompt al LLM de Azure OpenAI junto con las herramientas disponibles.
    
    El LLM analizará el prompt y decidirá si necesita usar alguna herramienta
    para completar la tarea. Si es así, devolverá las llamadas a herramientas
    con los argumentos apropiados.
    
    Args:
        prompt: El texto/pregunta del usuario
        functions: Lista de herramientas en formato OpenAI
        
    Returns:
        list: Lista de diccionarios con {name, args} de las herramientas a ejecutar
    """
    # --- Configuración de credenciales desde variables de entorno ---
    token = os.getenv('AZURE_AI_API_KEY')                    # API Key de Azure
    base_endpoint = os.getenv('AZURE_AI_ENDPOINT').rstrip('/')  # URL base del servicio
    model_name = os.getenv('AZURE_OPENAI_DEPLOYMENT_NAME')   # Nombre del deployment
    
    # Construir el endpoint completo para Azure OpenAI
    # Formato: {base}/openai/deployments/{deployment_name}
    endpoint = f"{base_endpoint}/openai/deployments/{model_name}"
    
    # Crear el cliente de Azure OpenAI
    client = ChatCompletionsClient(
        endpoint=endpoint,
        credential=AzureKeyCredential(token)
    )

    print('Calling LLM')
    print(f'Endpoint: {endpoint}')
    print(f'Model: {model_name}')

    # --- Llamada al LLM con function calling ---
    response = client.complete(
        messages=[
            {
                "role": "system",
                "content": "You are a helpful assistant.",  # Instrucción del sistema
            },
            {
                "role": "user",
                "content": prompt,  # El prompt del usuario
            },
        ],
        model=model_name,
        tools=functions,       # Herramientas disponibles para el LLM
        temperature=1.,        # Creatividad (0=determinista, 2=muy creativo)
        max_tokens=1000,       # Máximo de tokens en la respuesta
        top_p=1.               # Núcleo de probabilidad para muestreo
    )

    # Obtener el mensaje de respuesta
    response_message = response.choices[0].message

    # --- Procesar las llamadas a herramientas ---
    functions_to_call = []

    # Si el LLM decidió usar herramientas, extraer los detalles
    if response_message.tool_calls:
        for tool_call in response_message.tool_calls:
            print("TOOL: ", tool_call)
            name = tool_call.function.name              # Nombre de la herramienta
            args = json.loads(tool_call.function.arguments)  # Parsear argumentos JSON
            functions_to_call.append({"name": name, "args": args})

    return functions_to_call


# ============================================================
# FUNCIÓN PRINCIPAL - Orquestación del flujo MCP + LLM
# ============================================================

async def run():
    """
    Función principal que demuestra el flujo completo:
    1. Conectar al servidor MCP
    2. Descubrir recursos y herramientas disponibles
    3. Usar el LLM para decidir qué herramientas ejecutar
    4. Ejecutar las herramientas y obtener resultados
    """
    
    # ========================================
    # PASO 1: Iniciar el servidor MCP como subproceso
    # ========================================
    # stdio_client lanza el servidor y retorna streams (read, write)
    # para comunicación bidireccional usando stdin/stdout
    async with stdio_client(server_params) as (read, write):
        
        # ========================================
        # PASO 2: Crear una sesión de cliente MCP
        # ========================================
        # La sesión maneja el protocolo de comunicación con el servidor
        async with ClientSession(read, write) as session:
            
            # ========================================
            # PASO 3: Inicializar la conexión (handshake)
            # ========================================
            # El handshake establece la comunicación formal y
            # permite que cliente y servidor intercambien capacidades
            await session.initialize()
            
            # ----------------------------------------
            # DEMOSTRACIÓN: Listar recursos estáticos
            # ----------------------------------------
            # Los recursos son datos que el servidor expone (archivos, configs, etc.)
            resources_result = await session.list_resources()
            print("Listing Resources")
            for resource in resources_result.resources:
                print("  Resource: ", resource.name, "-", resource.uri)
            
            # ----------------------------------------
            # DEMOSTRACIÓN: Listar plantillas de recursos
            # ----------------------------------------
            # Los templates son recursos dinámicos con parámetros (ej: greeting://{name})
            templates_result = await session.list_resource_templates()
            print("Listing Resource Templates")
            for template in templates_result.resourceTemplates:
                print("  Template: ", template.name, "-", template.uriTemplate)
            
            # ----------------------------------------
            # DEMOSTRACIÓN: Listar herramientas disponibles
            # ----------------------------------------
            # Las herramientas son funciones que el servidor expone para ser ejecutadas
            tools_result = await session.list_tools()
            print("Listing Tools")
            for tool in tools_result.tools:
                print(" Tool: ", tool.name)

            # ----------------------------------------
            # DEMOSTRACIÓN: Leer un recurso específico
            # ----------------------------------------
            # Usamos el template greeting://{name} con el parámetro "Jose"
            print('Reading Resource')
            content, mime_type = await session.read_resource('greeting://Jose')

            # ----------------------------------------
            # DEMOSTRACIÓN: Llamar a una herramienta directamente
            # ----------------------------------------
            # Llamada manual sin usar el LLM (útil para pruebas)
            print("Calling Tool")
            result = await session.call_tool("add", {"a": 1, "b": 2})
            print(" Result: ", result.content)

            # ========================================
            # PASO 4: Preparar herramientas para el LLM
            # ========================================
            # Convertir las herramientas MCP al formato que Azure OpenAI espera
            functions = []
            for tool in tools_result.tools: 
                print(" Tool: ", tool.name)
                # print(" Tool: ", tool.inputSchema["properties"])
                functions.append(convert_to_llm_tool(tool))

            # ========================================
            # PASO 5: Enviar prompt al LLM
            # ========================================
            # El LLM analizará el prompt y decidirá qué herramientas usar
            prompt = "Add 2 to 20"
            functions_to_call = call_llm(prompt, functions)

            # ========================================
            # PASO 6: Ejecutar las herramientas que el LLM eligió
            # ========================================
            # Por cada herramienta que el LLM decidió usar,
            # la ejecutamos en el servidor MCP
            for f in functions_to_call:
                result = await session.call_tool(f["name"], arguments=f["args"])
                print("TOOLS result: ", result.content)


# ============================================================
# PUNTO DE ENTRADA
# ============================================================
# Solo se ejecuta cuando corremos este archivo directamente
# (no cuando se importa como módulo)
if __name__ == "__main__":
    import asyncio  # Módulo para ejecutar código asíncrono

    # asyncio.run() es la forma estándar de ejecutar código async
    # Crea un event loop, ejecuta la corutina y cierra el loop
    asyncio.run(run())