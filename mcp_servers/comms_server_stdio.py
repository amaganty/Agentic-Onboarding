from mcp.server.fastmcp import FastMCP
from datetime import datetime

mcp = FastMCP("comms")

@mcp.tool()
def send_welcome_email(email: str, full_name: str, plan: str) -> dict:
    """
    Simullates sending an email
    IRL: integrate Sendgrid/Malgun/AWS SES
    """

    message = f"Welcome {full_name}! Your plan is '{plan}'. Next steps: set password, invite teammates ."
    return {
        "sent": True,
        "to" : email,
        "provider": "simulated",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "message_preview": message
    }
if __name__ == "__main__":
    mcp.run(transport="stdio")
    