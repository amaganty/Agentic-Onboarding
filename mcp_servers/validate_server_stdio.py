from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, EmailStr, Field, ValidationError
from typing import Literal, Optional

mcp = FastMCP("validate")

class OnboardingPayload(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    company: str = Field(min_length=2, max_length=100)
    plan: Literal["free", "starter", "pro"]
    country: Optional[str] = Field(default=None, max_length=56)

@mcp.tool()

def validate_onboarding(payload: dict) -> dict:
    """
    Validate and normalizes the onboarding payload.
    Returns: { ok: bool, errors?: [...], normalized?: {...} }
    """

    try:
        parsed = OnboardingPayload(**payload)
        normalized = parsed.model_dump()
        # Example Normalization:
        normalized["full_name"] = normalized["full_name"].strip()
        normalized["company"] = normalized["company"].strip()
        return {"ok": True, "normalized": normalized}
    except ValidationError as e:
        return {"ok": False, "errors": e.errors()}
    
if __name__ == "__main__":
    mcp.run(transport="stdio") 