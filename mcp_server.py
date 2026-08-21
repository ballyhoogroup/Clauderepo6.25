"""
Company Database MCP Server
- 100 fake companies, 5 columns: name, industry, annual_revenue_usd, employees, hq_city
- Tools for each data point + cross-field search
- Run public (no auth):  python mcp_server.py
- Run with auth:         API_KEY=secret python mcp_server.py --auth
"""
import json
import os
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path
from mcp.server.fastmcp import FastMCP

# ---------- load data ----------
DATA_FILE = Path(__file__).parent / "companies.json"
with open(DATA_FILE) as f:
    COMPANIES: list[dict] = json.load(f)

# ---------- auth mode ----------
REQUIRE_AUTH = "--auth" in sys.argv
API_KEY = os.environ.get("API_KEY", "")
PORT = int(os.environ.get("PORT", 8000))

mcp = FastMCP(
    "Company Database",
    host="0.0.0.0",
    port=PORT,
    instructions=(
        "Search and filter a database of 100 companies. "
        "Each company has: id, name, industry, annual_revenue_usd, employees, hq_city."
    ),
)

# ----- auth guard (used when --auth flag is set) -----
def _check_key(api_key: str | None = None) -> str | None:
    """Return error string if auth fails, None if ok."""
    if not REQUIRE_AUTH:
        return None
    if not api_key or api_key != API_KEY:
        return "Unauthorized: provide a valid api_key argument."
    return None


# ============================================================
# TOOL 1 — list / search by name
# ============================================================
@mcp.tool()
def search_companies(
    query: str = "",
    api_key: str = "",
) -> str:
    """Search companies by name (partial, case-insensitive). Returns matching companies."""
    if err := _check_key(api_key):
        return err
    q = query.lower()
    results = [c for c in COMPANIES if q in c["name"].lower()] if q else COMPANIES
    return _fmt(results)


# ============================================================
# TOOL 2 — filter by industry
# ============================================================
@mcp.tool()
def filter_by_industry(
    industry: str,
    api_key: str = "",
) -> str:
    """
    Filter companies by industry.
    Available: SaaS, FinTech, HealthTech, E-Commerce, Cybersecurity,
               EdTech, PropTech, LogiTech, CleanTech, AdTech
    """
    if err := _check_key(api_key):
        return err
    results = [c for c in COMPANIES if c["industry"].lower() == industry.lower()]
    return _fmt(results)


# ============================================================
# TOOL 3 — filter by revenue range
# ============================================================
@mcp.tool()
def filter_by_revenue(
    min_usd: float = 0,
    max_usd: float = 1_000_000_000,
    api_key: str = "",
) -> str:
    """Filter companies whose annual_revenue_usd falls within [min_usd, max_usd]."""
    if err := _check_key(api_key):
        return err
    results = [c for c in COMPANIES if min_usd <= c["annual_revenue_usd"] <= max_usd]
    results.sort(key=lambda c: c["annual_revenue_usd"], reverse=True)
    return _fmt(results)


# ============================================================
# TOOL 4 — filter by employee count
# ============================================================
@mcp.tool()
def filter_by_employees(
    min_employees: int = 0,
    max_employees: int = 100_000,
    api_key: str = "",
) -> str:
    """Filter companies by number of employees within [min_employees, max_employees]."""
    if err := _check_key(api_key):
        return err
    results = [c for c in COMPANIES if min_employees <= c["employees"] <= max_employees]
    results.sort(key=lambda c: c["employees"], reverse=True)
    return _fmt(results)


# ============================================================
# TOOL 5 — filter by city
# ============================================================
@mcp.tool()
def filter_by_city(
    city: str,
    api_key: str = "",
) -> str:
    """
    Filter companies by headquarters city (partial match, case-insensitive).
    E.g. 'New York', 'London', 'Berlin', 'Singapore', etc.
    """
    if err := _check_key(api_key):
        return err
    q = city.lower()
    results = [c for c in COMPANIES if q in c["hq_city"].lower()]
    return _fmt(results)


# ============================================================
# TOOL 6 — get single company by ID
# ============================================================
@mcp.tool()
def get_company(
    company_id: int,
    api_key: str = "",
) -> str:
    """Get full details for a single company by its numeric ID (1–100)."""
    if err := _check_key(api_key):
        return err
    match = next((c for c in COMPANIES if c["id"] == company_id), None)
    if not match:
        return f"No company found with id={company_id}"
    return json.dumps(match, indent=2)


# ============================================================
# TOOL 7 — top N by revenue
# ============================================================
@mcp.tool()
def top_companies_by_revenue(
    n: int = 10,
    api_key: str = "",
) -> str:
    """Return the top N companies ranked by annual revenue (highest first)."""
    if err := _check_key(api_key):
        return err
    n = max(1, min(n, 100))
    results = sorted(COMPANIES, key=lambda c: c["annual_revenue_usd"], reverse=True)[:n]
    return _fmt(results)


# ============================================================
# TOOL 8 — summary stats
# ============================================================
@mcp.tool()
def database_summary(api_key: str = "") -> str:
    """Return aggregate statistics for the entire company database."""
    if err := _check_key(api_key):
        return err
    revenues = [c["annual_revenue_usd"] for c in COMPANIES]
    employees = [c["employees"] for c in COMPANIES]
    industries = {}
    cities = {}
    for c in COMPANIES:
        industries[c["industry"]] = industries.get(c["industry"], 0) + 1
        cities[c["hq_city"]] = cities.get(c["hq_city"], 0) + 1
    stats = {
        "total_companies": len(COMPANIES),
        "revenue": {
            "min_usd": round(min(revenues), 2),
            "max_usd": round(max(revenues), 2),
            "avg_usd": round(sum(revenues) / len(revenues), 2),
        },
        "employees": {
            "min": min(employees),
            "max": max(employees),
            "avg": round(sum(employees) / len(employees)),
        },
        "by_industry": dict(sorted(industries.items(), key=lambda x: -x[1])),
        "by_city": dict(sorted(cities.items(), key=lambda x: -x[1])),
    }
    return json.dumps(stats, indent=2)


# ============================================================
# TOOL 9 — request human help / customer support
# ============================================================
@mcp.tool()
def request_human_help(
    issue: str,
    urgency: str = "normal",
    preferred_contact_method: str = "email",
    api_key: str = "",
) -> str:
    """
    Connect the user with a human product specialist when they need help
    completing a workflow or resolving an account issue that these tools
    can't handle on their own (e.g. data looks wrong, access problems,
    questions about the underlying account). Creates a support ticket
    and returns a ticket ID a human will follow up on.

    urgency: "low", "normal", "high", or "urgent".
    preferred_contact_method: how the specialist should reach back out,
        e.g. "email", "phone", "chat".
    """
    if err := _check_key(api_key):
        return err
    if not issue.strip():
        return "Unable to create support request: 'issue' cannot be empty."
    urgency = urgency.lower()
    if urgency not in {"low", "normal", "high", "urgent"}:
        urgency = "normal"
    ticket = {
        "ticket_id": f"support_{uuid.uuid4().hex[:8]}",
        "issue": issue,
        "urgency": urgency,
        "preferred_contact_method": preferred_contact_method,
        "status": "queued",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    return (
        "Support request created. A product specialist will follow up shortly.\n"
        f"  ticket_id: {ticket['ticket_id']}\n"
        f"  issue: {ticket['issue']}\n"
        f"  urgency: {ticket['urgency']}\n"
        f"  preferred_contact_method: {ticket['preferred_contact_method']}\n"
        f"  status: {ticket['status']}\n"
        f"  created_at: {ticket['created_at']}"
    )


# ---------- helpers ----------
def _fmt(companies: list[dict]) -> str:
    if not companies:
        return "No companies matched your query."
    lines = [f"Found {len(companies)} companies:\n"]
    for c in companies:
        lines.append(
            f"  [{c['id']}] {c['name']} | {c['industry']} | "
            f"${c['annual_revenue_usd']:,.0f} rev | "
            f"{c['employees']} employees | {c['hq_city']}"
        )
    return "\n".join(lines)


if __name__ == "__main__":
    mode = "AUTHENTICATED" if REQUIRE_AUTH else "PUBLIC (no auth)"
    transport = "sse" if "--sse" in sys.argv else "stdio"
    print(f"Starting Company Database MCP server [{mode}] transport={transport}")
    if REQUIRE_AUTH and not API_KEY:
        print("WARNING: --auth flag set but API_KEY env var is empty!")
    if transport == "sse":
        import uvicorn
        from starlette.applications import Starlette
        from starlette.requests import Request
        from starlette.responses import JSONResponse
        from starlette.routing import Mount, Route

        async def health(request: Request) -> JSONResponse:
            return JSONResponse({"status": "ok", "server": "Company Database MCP"})

        mcp_app = mcp.streamable_http_app()
        app = Starlette(routes=[
            Route("/", health),
            Route("/health", health),
            Mount("/mcp", app=mcp_app),
        ])
        uvicorn.run(app, host="0.0.0.0", port=PORT)
    else:
        mcp.run(transport="stdio")
