
import asyncio

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():

    server_params = StdioServerParameters(
        command="python",
        args=["-m", "app.tools.mcp_server"]
    )

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            # List available MCP tools
            tools = await session.list_tools()

            print("\nAvailable MCP Tools:")

            for tool in tools.tools:
                print("-", tool.name)

            # Call the employee details tool
            result = await session.call_tool(
                "get_my_employee_details",
                arguments={}
            )

            print("\nEmployee Details:")
            print(result.content)


if __name__ == "__main__":
    asyncio.run(main())
