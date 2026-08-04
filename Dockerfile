# genTech-shop — MCP Server Docker image
# Multi-network gaming intelligence: Steam deals, releases, POE2 builds, hub status.
FROM python:3.11-slim

WORKDIR /app

# Install the FastMCP runtime + dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the server source
COPY server.py .
COPY plugin.json .

# Default: stdio transport (MCP standard) — what Glama's build test expects.
# Remote (SSE/HTTP) transport via override:
#   docker run <img> --transport sse --port 8000 --host 0.0.0.0
EXPOSE 8000
ENTRYPOINT ["python", "-m", "fastmcp", "run", "server.py:mcp"]
