import asyncio
import sys
import base64
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def run():
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["server.py"],
        env=None
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            print("--- Test 1: File I/O ---")
            # Write a file
            print("Writing to 'data.csv'...")
            await session.call_tool("write_file", arguments={"path": "data.csv", "content": "id,value\n1,10\n2,20\n3,30"})
            
            # Read it back
            print("Reading 'data.csv'...")
            result_read = await session.call_tool("read_file", arguments={"path": "data.csv"})
            print(f"Content:\n{result_read.content[0].text}")

            print("\n--- Test 2: Plotting ---")
            # Install matplotlib if needed (it might take a while, so we assume it's there or install it)
            # For this test, we'll try to install it first just in case
            print("Installing matplotlib (this might take a moment)...")
            await session.call_tool("install_package", arguments={"package_name": "matplotlib"})

            # Generate a plot
            code_plot = """
import matplotlib.pyplot as plt
plt.figure()
plt.plot([1, 2, 3], [10, 20, 5])
plt.title("Sample Plot")
# No need to show() or save(), the server handles it!
"""
            print("Executing plotting code...")
            result_plot = await session.call_tool("execute_python", arguments={"code": code_plot})
            
            print("Result Content Types:")
            for c in result_plot.content:
                print(f"- {c.type}")
                if c.type == "text":
                    print(f"  Text: {c.text[:200]}...") # Print start of text
                if c.type == "image":
                    print(f"  (Image data length: {len(c.data)})")

if __name__ == "__main__":
    asyncio.run(run())
