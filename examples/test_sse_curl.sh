#!/bin/bash
# Simple SSE test using curl
# Usage: 
#   1. Start server: mcp-executor --transport sse --port 8000
#   2. Run this script: ./examples/test_sse_curl.sh

BASE_URL="http://localhost:8000"

echo "============================================"
echo "MCP SSE Server Test (using curl)"
echo "============================================"
echo ""

# Check if server is running
echo "[1] Checking if server is running..."
if curl -s -o /dev/null -w "" --connect-timeout 2 "$BASE_URL/sse"; then
    echo "    ✓ Server is reachable"
else
    echo "    ✗ Server not running. Start it with:"
    echo "      mcp-executor --transport sse --port 8000"
    exit 1
fi
echo ""

# Connect to SSE and get session endpoint
echo "[2] Connecting to SSE endpoint..."
echo "    URL: $BASE_URL/sse"
echo ""

# Start SSE listener in background and capture messages endpoint
SSE_OUTPUT=$(timeout 3 curl -s -N "$BASE_URL/sse" 2>/dev/null | head -5)
echo "    SSE Response:"
echo "$SSE_OUTPUT" | sed 's/^/    /'
echo ""

# Extract the messages endpoint from SSE response
MESSAGES_URL=$(echo "$SSE_OUTPUT" | grep -o 'http://[^"]*messages[^"]*' | head -1)
if [ -z "$MESSAGES_URL" ]; then
    MESSAGES_URL="$BASE_URL/messages/"
fi
echo "    Messages endpoint: $MESSAGES_URL"
echo ""

# Send initialize request
echo "[3] Sending initialize request..."
INIT_RESPONSE=$(curl -s -X POST "$MESSAGES_URL" \
    -H "Content-Type: application/json" \
    -d '{
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {
                "name": "curl-test",
                "version": "1.0.0"
            }
        }
    }')
echo "    Response: $INIT_RESPONSE"
echo ""

# Send initialized notification
echo "[4] Sending initialized notification..."
curl -s -X POST "$MESSAGES_URL" \
    -H "Content-Type: application/json" \
    -d '{
        "jsonrpc": "2.0",
        "method": "notifications/initialized"
    }'
echo ""

# List tools
echo "[5] Listing available tools..."
TOOLS_RESPONSE=$(curl -s -X POST "$MESSAGES_URL" \
    -H "Content-Type: application/json" \
    -d '{
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/list",
        "params": {}
    }')
echo "    Response: $TOOLS_RESPONSE"
echo ""

# Execute Python code
echo "[6] Executing Python code..."
EXEC_RESPONSE=$(curl -s -X POST "$MESSAGES_URL" \
    -H "Content-Type: application/json" \
    -d '{
        "jsonrpc": "2.0",
        "id": 3,
        "method": "tools/call",
        "params": {
            "name": "execute_python",
            "arguments": {
                "code": "print(\"Hello from SSE!\")\nx = 2 + 2\nprint(f\"2 + 2 = {x}\")"
            }
        }
    }')
echo "    Response: $EXEC_RESPONSE"
echo ""

echo "============================================"
echo "Test complete!"
echo "============================================"
