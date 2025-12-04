import pytest

@pytest.mark.anyio
async def test_state_persistence(mcp_client):
    """Test that variables persist between execution calls."""
    # Step 1: Define a variable
    code1 = "x = 42\nprint(f'Defined x = {x}')"
    await mcp_client.call_tool("execute_python", arguments={"code": code1})
    
    # Step 2: Use the variable
    code2 = "print(f'Value of x is still {x}')\nx += 10"
    result2 = await mcp_client.call_tool("execute_python", arguments={"code": code2})
    text2 = next(c.text for c in result2.content if c.type == "text")
    assert "Value of x is still 42" in text2

    # Step 3: Check modified value
    code3 = "print(f'New value of x is {x}')"
    result3 = await mcp_client.call_tool("execute_python", arguments={"code": code3})
    text3 = next(c.text for c in result3.content if c.type == "text")
    assert "New value of x is 52" in text3

@pytest.mark.anyio
async def test_package_installation(mcp_client):

    """Test package installation and usage."""
    # Install a small package
    pkg = "colorama"
    install_result = await mcp_client.call_tool("install_package", arguments={"package_name": pkg})
    install_text = next(c.text for c in install_result.content if c.type == "text")
    
    # It might say "Successfully installed", "Requirement already satisfied", or "Audited"
    assert any(x in install_text.lower() for x in ["installed", "satisfied", "audited"])
    
    # Use the package
    code_pkg = "import colorama; from colorama import Fore; print(Fore.GREEN + 'Colorama is working!' + Fore.RESET)"
    result_pkg = await mcp_client.call_tool("execute_python", arguments={"code": code_pkg})
    text_pkg = next(c.text for c in result_pkg.content if c.type == "text")
    assert "Colorama is working!" in text_pkg

