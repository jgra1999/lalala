from mcp.server.fastmcp import FastMCP

mcp = FastMCP("DEMO")

@mcp.tool()
def add(a: int, b: int) -> int:
    """Returns the sum of two integers."""
    return a + b

@mcp.tool()
def subtract(a: int, b: int) -> int:
    """Returns the difference of two integers."""
    return a - b

@mcp.tool()
def multiply(a: int, b: int) -> int:
    """Returns the product of two integers."""
    return a * b

@mcp.tool()
def divide(a: int, b: int) -> float:
    """Returns the division of two integers."""
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b


@mcp.resource('greeting://{name}')
def get_greeting(name: str) -> str:
    """Returns a greeting for the given name."""
    return f"Hello {name}"
