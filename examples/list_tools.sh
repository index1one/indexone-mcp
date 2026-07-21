#!/usr/bin/env bash
# Raw JSON-RPC against the Index One MCP server — no SDK, no client.
#
#   INDEXONE_API_KEY=... ./list_tools.sh
#
# The server speaks stateless streamable HTTP: every request is self-contained,
# only POST is accepted, and responses come back as plain JSON.

set -euo pipefail

ENDPOINT="https://api.indexone.io/mcp"

curl -sS -X POST "$ENDPOINT" \
  -H "content-type: application/json" \
  -H "accept: application/json, text/event-stream" \
  -H "x-api-key: ${INDEXONE_API_KEY:?set INDEXONE_API_KEY}" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'

# Call a tool the same way:
#
# curl -sS -X POST "$ENDPOINT" \
#   -H "content-type: application/json" \
#   -H "accept: application/json, text/event-stream" \
#   -H "x-api-key: $INDEXONE_API_KEY" \
#   -d '{"jsonrpc":"2.0","id":2,"method":"tools/call",
#        "params":{"name":"list_workflows","arguments":{"scope":"public","limit":5}}}'
