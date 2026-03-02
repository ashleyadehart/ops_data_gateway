import uuid
from typing import Optional


def new_uuid() -> str:
    return str(uuid.uuid4())


def get_or_create_trace_id(trace_id: Optional[str]) -> str:
    if trace_id and trace_id.strip():
        return trace_id.strip()
    return f"trace_{uuid.uuid4()}"