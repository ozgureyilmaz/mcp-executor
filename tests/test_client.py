import pytest
import math

@pytest.mark.anyio
async def test_client_connection(mcp_client):

    """Test basic client connection and tool listing."""
    # List tools
    tools = await mcp_client.list_tools()
    tool_names = [t.name for t in tools.tools]
    
    assert "execute_python" in tool_names
    assert "install_package" in tool_names
    assert "read_file" in tool_names
    
    # Execute simple code
    code = "print('Hello from MCP Client!')\nimport math\nprint(f'Sqrt of 16 is {math.sqrt(16)}')"
    result = await mcp_client.call_tool("execute_python", arguments={"code": code})
    
    # Check result
    text_content = next(c.text for c in result.content if c.type == "text")
    assert "Hello from MCP Client!" in text_content
    assert "Sqrt of 16 is 4.0" in text_content

