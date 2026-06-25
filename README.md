# Simple MCP App

A Model Context Protocol (MCP) server with 4 ready-to-use tools, compatible with ChatGPT, Claude, and any MCP-supporting client.

## Tools

| Tool | Description |
|---|---|
| `get_current_time` | Returns current UTC time |
| `calculate` | Evaluates math expressions safely |
| `get_weather` | Live weather for any city (no API key needed) |
| `word_count` | Counts words, chars, and sentences in text |

## Setup

```bash
pip install -r requirements.txt
```

## Run the MCP server

```bash
python mcp_server.py
```

Or via the MCP CLI (recommended for testing):

```bash
mcp dev mcp_server.py
```

## Connect to ChatGPT

ChatGPT supports MCP via its **Connectors** feature (ChatGPT Plus/Team/Enterprise).

1. Go to **ChatGPT → Settings → Connectors → Add MCP Server**
2. Set the command to: `python /path/to/mcp_server.py`
3. Transport: **stdio**
4. Save and start a new chat — the tools will be available automatically.

## Connect to Claude Desktop

Add to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "my-mcp-app": {
      "command": "python",
      "args": ["/absolute/path/to/mcp_server.py"]
    }
  }
}
```

## Deploy as HTTP server (for remote access)

```bash
# Install with SSE support
pip install "mcp[cli]"

# Run with SSE transport instead of stdio
mcp run mcp_server.py --transport sse --port 8000
```

Then point ChatGPT or any MCP client to `http://localhost:8000/sse`.
