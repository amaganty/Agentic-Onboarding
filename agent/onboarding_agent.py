from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.tools import load_mcp_tools
from .state import OnboardingState
import os
import json
from typing import Any, Dict

from langchain_mcp_adapters.client import MultiServerMCPClient

def _unwrap_tool_result(result: Any) -> Dict[str, Any]:
    """
    Normalizes MCP/LangChain tool outputs into a plain dict payload.
    Handles:
    - dict payloads
    - dict envelopes: {"type":"text","text":"{...json...}"}
    - list wrappers
    - raw JSON strings
    """
    # Case 1: already a dict
    if isinstance(result, dict):
        # If it's an envelope with JSON text inside
        if result.get("type") == "text" and isinstance(result.get("text"), str):
            text = result["text"].strip()
            try:
                return json.loads(text)
            except json.JSONDecodeError:
                # If it wasn't JSON, return the envelope as-is
                return result
        return result

    # Case 2: list wrapper (common)
    if isinstance(result, list) and len(result) >= 1:
        # If the first element is the actual payload/envelope, unwrap it recursively
        return _unwrap_tool_result(result[0])

    # Case 3: string JSON
    if isinstance(result, str):
        try:
            return json.loads(result)
        except json.JSONDecodeError:
            raise TypeError(f"Tool returned non-JSON string: {result!r}")

    raise TypeError(f"Unexpected tool result type: {type(result)} -> {result!r}")

def get_mcp_client():
    base_dir = os.path.dirname(os.path.dirname(__file__))  # project root (agent/..)
    python_exe = os.path.join(base_dir, "venv", "Scripts", "python.exe")

    def script(path):
        return os.path.join(base_dir, path)

    return MultiServerMCPClient(
        {
            "validate": {
                "transport": "stdio",
                "command": python_exe,
                "args": [script("mcp_servers/validate_server_stdio.py")],
            },
            "crm": {
                "transport": "stdio",
                "command": python_exe,
                "args": [script("mcp_servers/crm_server_stdio.py")],
            },
            "comms": {
                "transport": "stdio",
                "command": python_exe,
                "args": [script("mcp_servers/comms_server_stdio.py")],
            },
        }
    )


async def _call_tool(client, server_name: str, tool_name: str, tool_args: dict):
    async with client.session(server_name) as session:
        tools = await load_mcp_tools(session)
        tool = next((t for t in tools if t.name == tool_name), None)
        if tool is None:
            raise RuntimeError(
                f"Tool '{tool_name}' not found on server '{server_name}'. Available: {[t.name for t in tools]}"
            )

        raw = await tool.ainvoke(tool_args)
        return _unwrap_tool_result(raw)


async def run_onboarding(state: OnboardingState) -> OnboardingState:
    client = get_mcp_client()

    # 1) Validate
    state.steps.append("validate_payload")
    validate = await _call_tool(client, "validate", "validate_onboarding", {"payload": state.raw_payload})
    state.outputs["validate"] = validate

    if not validate.get("ok"):
        state.errors.append({"step": "validate_payload", "details": validate.get("errors", [])})
        return state

    state.normalized_payload = validate["normalized"]

    # 2) Create CRM record
    state.steps.append("create_customer_record")
    crm = await _call_tool(client, "crm", "create_customer_record", {"customer": state.normalized_payload})
    state.outputs["crm"] = crm
    state.customer_id = crm.get("customer_id")

    # 3) Send welcome email
    state.steps.append("send_welcome_email")
    comms = await _call_tool(
        client,
        "comms",
        "send_welcome_email",
        {
            "email": state.normalized_payload["email"],
            "full_name": state.normalized_payload["full_name"],
            "plan": state.normalized_payload["plan"],
        },
    )
    state.outputs["comms"] = comms

    # 4) Dashboard payload (local)
    state.steps.append("build_dashboard_payload")
    state.outputs["dashboard"] = {
        "metric": "onboarding_completed",
        "value": 1,
        "unit": "customers",
        "trend": "up",
        "customer_id": state.customer_id,
    }

    return state
