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

### HTTP mode (for remote access)

```bash
# Public
python mcp_server.py --sse

# Authenticated
API_KEY=mysecretkey python mcp_server.py --sse --auth
```

This starts a Streamable HTTP MCP endpoint at `http://localhost:8000/mcp`
(plus `/` and `/health` for health checks). `PORT` is read from the
environment if set (defaults to 8000).

## Deploy to Render

1. Push this repo to GitHub (already done if you're reading this from the repo).
2. In the Render dashboard: **New → Blueprint**, pick this repo. Render will
   read `render.yaml` and configure the service automatically
   (`pip install -r requirements.txt` / `python mcp_server.py --sse`).
   - No `render.yaml`? Create a **Web Service** manually instead, with:
     - Runtime: Python 3
     - Build command: `pip install -r requirements.txt`
     - Start command: `python mcp_server.py --sse`
3. To require an API key, add an `API_KEY` env var in the Render dashboard
   and change the start command to `python mcp_server.py --sse --auth`.
4. Deploy. Render assigns an HTTPS URL like `https://company-db-mcp.onrender.com`.
   - MCP endpoint (for clients): `https://company-db-mcp.onrender.com/mcp`
   - Health check: `https://company-db-mcp.onrender.com/health`

Free-tier Render web services spin down after inactivity, so the first
request after a period of no traffic may take ~30-60s to respond.

## Connect to ChatGPT

ChatGPT supports MCP via its **Connectors** feature (ChatGPT Plus/Team/Enterprise).

**Local (stdio):**
1. **ChatGPT → Settings → Connectors → Add MCP Server**
2. Command: `python /absolute/path/to/mcp_server.py`
3. Transport: `stdio`
4. Save and open a new chat — all 8 tools appear automatically.

**Remote (e.g. after deploying to Render):**
1. **ChatGPT → Settings → Connectors → Add MCP Server**
2. URL: `https://<your-render-service>.onrender.com/mcp`
3. Transport: Streamable HTTP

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

For a remote deployment (e.g. Render), add it as a custom connector instead:
**Claude.ai / Claude Desktop → Settings → Connectors → Add custom connector**,
with URL `https://<your-render-service>.onrender.com/mcp`.

## Testing with MCP CLI

```bash
# Inspect tools
mcp dev mcp_server.py

# Test a tool call directly
mcp run mcp_server.py call filter_by_industry '{"industry": "SaaS"}'

# Test auth mode
API_KEY=secret mcp run mcp_server.py --auth call search_companies '{"query": "Nova", "api_key": "secret"}'
```
