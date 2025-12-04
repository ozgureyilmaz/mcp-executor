#!/usr/bin/env python3
"""
Example SSE client for the MCP Code Execution Server.

This demonstrates how to connect to and interact with the SSE transport.

Usage:
    1. Start the server: mcp-executor --transport sse --port 8000
    2. Run this client: python examples/test_sse_client.py
"""

import json
import requests
import sseclient  # pip install sseclient-py
import threading
import time

BASE_URL = "http://localhost:8000"


def listen_sse(session_url: str):
    """Listen to SSE events from the server."""
    print(f"[SSE] Connecting to {session_url}...")
    response = requests.get(session_url, stream=True)
    client = sseclient.SSEClient(response)
    
    for event in client.events():
        print(f"[SSE] Event: {event.event}")
        print(f"[SSE] Data: {event.data}")
        print()


def send_message(messages_url: str, message: dict) -> dict:
    """Send a JSON-RPC message to the server."""
    print(f"[CLIENT] Sending: {json.dumps(message, indent=2)}")
    response = requests.post(
        messages_url,
        json=message,
        headers={"Content-Type": "application/json"}
    )
    print(f"[CLIENT] Response status: {response.status_code}")
    if response.text:
        print(f"[CLIENT] Response: {response.text}")
    return response


def main():
    print("=" * 60)
    print("MCP SSE Client Test")
    print("=" * 60)
    print()
    
    # Step 1: Connect to SSE endpoint to get session
    print("[1] Connecting to SSE endpoint...")
    sse_url = f"{BASE_URL}/sse"
    
    # Start SSE listener in background
    sse_thread = threading.Thread(target=listen_sse, args=(sse_url,), daemon=True)
    sse_thread.start()
    
    # Wait for connection
    time.sleep(1)
    
    # Step 2: Initialize the connection
    print("\n[2] Sending initialize request...")
    messages_url = f"{BASE_URL}/messages/"
    
    init_message = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {
                "name": "test-sse-client",
                "version": "1.0.0"
            }
        }
    }
    send_message(messages_url, init_message)
    time.sleep(0.5)
    
    # Step 3: Send initialized notification
    print("\n[3] Sending initialized notification...")
    initialized_msg = {
        "jsonrpc": "2.0",
        "method": "notifications/initialized"
    }
    send_message(messages_url, initialized_msg)
    time.sleep(0.5)
    
    # Step 4: List available tools
    print("\n[4] Listing available tools...")
    list_tools_msg = {
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/list",
        "params": {}
    }
    send_message(messages_url, list_tools_msg)
    time.sleep(0.5)
    
    # Step 5: Execute some Python code
    print("\n[5] Executing Python code...")
    execute_msg = {
        "jsonrpc": "2.0",
        "id": 3,
        "method": "tools/call",
        "params": {
            "name": "execute_python",
            "arguments": {
                "code": "print('Hello from SSE!')\nx = 42\nprint(f'The answer is {x}')"
            }
        }
    }
    send_message(messages_url, execute_msg)
    time.sleep(1)
    
    # Wait for responses
    print("\n[*] Waiting for SSE responses...")
    time.sleep(2)
    
    print("\n" + "=" * 60)
    print("Test complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
