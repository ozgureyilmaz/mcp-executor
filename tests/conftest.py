import pytest
import sys
import os
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Ensure src is in python path
src_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src"))
if src_path not in sys.path:
    sys.path.insert(0, src_path)

@pytest.fixture
def anyio_backend():
    return "asyncio"

@pytest.fixture
def server_params():
    """Return the server parameters for stdio connection."""
    return StdioServerParameters(
        command=sys.executable,
        args=["-m", "mcp_executor.server"],
        env={**os.environ, "PYTHONPATH": src_path}
    )

@pytest.fixture
async def mcp_client(server_params):
    """Yield a connected MCP client session."""
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            yield session

