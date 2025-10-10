"""Simple test to verify the server loads correctly."""

import asyncio
from redact_mcp import mcp


async def main():
    """Test server initialization and list tools."""
    print(f"Server name: {mcp.name}")
    
    tools = await mcp.get_tools()
    print(f"\nNumber of tools: {len(tools)}")
    print("\nAvailable tools:")
    for tool_name, tool in tools.items():
        print(f"  - {tool_name}: {tool.description}")


if __name__ == "__main__":
    asyncio.run(main())
