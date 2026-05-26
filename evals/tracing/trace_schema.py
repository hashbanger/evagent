from dataclasses import dataclass
from typing import Optional, Dict


@dataclass
class TraceEvent:
    event_type: str
    node_name: str
    tool_name: Optional[str]
    input_data: Dict
    output_data: Dict
    timestamp: str
