
import asyncio
import json
import os
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def fetch_employee_details(employee_id: str):
    """Fetch employee details from PostgreSQL through the MCP server."""

    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "app.tools.mcp_server"]
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:

            await session.initialize()

            result = await session.call_tool(
                "get_employee_details",
                arguments={"employee_id": employee_id}
            )

            if result.isError:
                raise RuntimeError("MCP employee lookup failed.")

            if not result.content:
                raise RuntimeError("MCP returned an empty response.")

            response_text = result.content[0].text
            employee_data = json.loads(response_text)

            if "error" in employee_data:
                raise ValueError(employee_data["error"])

            return employee_data



def get_employee_details(employee_id: str = None):
    """
    Retrieve employee details using a provided employee ID.
    Ask for an ID if none is provided.
    """

    if not employee_id or not employee_id.strip():
        return {
            "message": "Please enter your employee ID to get an answer."
        }

    employee_id = employee_id.strip().upper()

    return asyncio.run(fetch_employee_details(employee_id))
