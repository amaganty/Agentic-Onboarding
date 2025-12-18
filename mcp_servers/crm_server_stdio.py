from mcp.server.fastmcp import FastMCP
import json
import os
from datetime import datetime

mcp = FastMCP("crm")

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "customers.json")

def _load():
    if not os.path.exists(DATA_PATH):
        return []
    try:
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if not content:
                return []
            return json.loads(content)
    except Exception:
        # If file is corrupted, reset to empty list
        return []

def save(rows):
    os.makedirs(os.path.dirname(DATA_PATH), exist_ok=True)
    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=2)

@mcp.tool()
def create_customer_record(customer: dict)-> dict:
    """
    Creates a customer record (idempotent by email)
    Returns: { customer_id: create_new, record}
    """

    rows = _load()
    existing = next((r for r in rows if r.get("email") == customer.get("email")), None)
    
    if existing:
        return {"customer_id": existing["customer_id"], "created_new": False, "record": existing}

    customer_id = f"cust_{len(rows)+1:05d}"
    record = {
        "customer_id": customer_id,
        **customer,
        "created_at": datetime.utcnow().isoformat() + "Z",
        "status": "onboarding_started",
    }
    rows.append(record)
    save(rows)
    return {"customer_id": customer_id, "created_new": True, "record": record}

if __name__ == "__main__":
    mcp.run(transport="stdio")