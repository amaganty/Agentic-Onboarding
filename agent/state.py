from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

@dataclass
class OnboardingState:
    raw_payload: Dict[str,any]
    normalized_payload: Optional[Dict[str,any]] = None
    customer_id: Optional[str] = None
    steps: List[str] =field(default_factory=list)
    outputs: Dict[str,Any] = field(default_factory=dict)
    errors: List[Dict[str,Any]] = field(default_factory=list)
