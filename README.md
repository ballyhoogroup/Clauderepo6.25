# Company Database MCP Server

A Model Context Protocol (MCP) server backed by 100 fake companies with 5 columns each.
Works with ChatGPT Connectors, Claude Desktop, and any MCP-compatible client.

## Database Schema

| Column | Type | Example |
|---|---|---|
| `id` | int | 1 |
| `name` | string | "NovaLabs Corp" |
| `industry` | string | "SaaS" |
| `annual_revenue_usd` | float | 70199195.30 |
| `employees` | int | 844 |
| `hq_city` | string | "London" |

## MCP Tools

| Tool | Description |
|---|---|
| `search_companies` | Search by company name (partial match) |
| `filter_by_industry` | Filter by industry vertical |
| `filter_by_revenue` | Filter by revenue range (min/max USD) |
| `filter_by_employees` | Filter by headcount range |
| `filter_by_city` | Filter by HQ city |
| `get_company` | Get full details by company ID |
| `top_companies_by_revenue` | Top N companies by revenue |
| `database_summary` | Aggregate stats across all 100 companies |
| `request_human_help` | Create a support ticket to connect the user with a human specialist |

## Setup

```bash
pip install -r requirements.txt
python generate_data.py   # creates companies.json
```

## Running the server

### Public mode (no authentication)

```bash
python mcp_server.py
```

All tools accept calls without any credentials.

### Private mode (API key required)

```bash
API_KEY=mysecretkey python mcp_server.py --auth
```

Every tool requires an `api_key` argument matching the `API_KEY` env var.
Calls with a missing or wrong key return `"Unauthorized: provide a valid api_key argument."`

### HTTP/SSE mode (for remote access)

```bash
# Public
mcp run mcp_server.py --transport sse --port 8000

# Authenticated
API_KEY=mysecretkey mcp run mcp_server.py --transport sse --port 8000 --auth
```

Connect ChatGPT to: `http://localhost:8000/sse`

## Connect to ChatGPT

ChatGPT supports MCP via its **Connectors** feature (ChatGPT Plus/Team/Enterprise).

1. **ChatGPT → Settings → Connectors → Add MCP Server**
2. Command: `python /absolute/path/to/mcp_server.py`
3. Transport: `stdio`
4. Save and open a new chat — all 9 tools appear automatically.

For authenticated mode, set `API_KEY=...` in your environment before running.

## Connect to Claude Desktop

Add to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "company-db": {
      "command": "python",
      "args": ["/absolute/path/to/mcp_server.py"],
      "env": {
        "API_KEY": "mysecretkey"
      }
    }
  }
}
```

Add `"--auth"` to `args` to enable authentication enforcement.

## Testing with MCP CLI

```bash
# Inspect tools
mcp dev mcp_server.py

# Test a tool call directly
mcp run mcp_server.py call filter_by_industry '{"industry": "SaaS"}'

# Test auth mode
API_KEY=secret mcp run mcp_server.py --auth call search_companies '{"query": "Nova", "api_key": "secret"}'
```
