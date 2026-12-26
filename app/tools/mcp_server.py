
import os

from mcp.server.fastmcp import FastMCP
from app.tools.database import get_employee_by_id

mcp = FastMCP("GoAified Employee Database")


@mcp.tool()
def get_employee_details(employee_id: str) -> dict:
    """
    Retrieve employee information using a dynamically provided employee ID.

    Args:
        employee_id: Employee ID such as EMP001, EMP002, EMP003.
    """
    if not employee_id or not employee_id.strip():
        return {"error": "Employee ID is required."}

    employee_id = employee_id.strip().upper()

    employee = get_employee_by_id(employee_id)

    if not employee:
        return {"error": f"No employee found with ID {employee_id}."}

    return {
        "employee_id": employee["employee_id"],
        "full_name": employee["full_name"],
        "department": employee["department"],
        "job_title": employee["job_title"],
        "leave_balance": employee["leave_balance"],
        "manager": employee["manager"]
    }


# Keep the existing tool temporarily for backward compatibility.
@mcp.tool()
def get_my_employee_details() -> dict:
    """
    Retrieve employee details using the default demo employee ID.
    This tool is retained temporarily for the existing integration.
    """
    employee_id = os.getenv("DEMO_EMPLOYEE_ID")

    if not employee_id:
        return {"error": "DEMO_EMPLOYEE_ID is not configured."}

    return get_employee_details(employee_id)


if __name__ == "__main__":
    mcp.run(transport="stdio")
