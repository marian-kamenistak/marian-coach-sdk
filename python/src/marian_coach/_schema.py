"""Shared helpers for the LangChain and LlamaIndex extras: tools come from the live OpenAPI spec."""
from typing import Any, Callable, Dict, List, Optional, Tuple

from .client import MarianCoach


def operations(client: MarianCoach, spec: Optional[Dict[str, Any]] = None) -> List[Tuple[str, str, Dict[str, Any]]]:
    """(tool id, description, input JSON Schema) for every POST operation in the spec."""
    spec = spec or client.spec()
    schemas = spec["components"]["schemas"]
    out = []
    for item in spec["paths"].values():
        op = item.get("post")
        if not op:
            continue
        ref = op["requestBody"]["content"]["application/json"]["schema"]["$ref"].rsplit("/", 1)[-1]
        schema = {k: v for k, v in schemas[ref].items() if k != "$schema"}
        desc = f"{op.get('summary', '')}. {op.get('description', '')}".replace("Marian Kamenistak", "Marian")
        out.append((op["operationId"], desc, schema))
    return out


def run_tool(client: MarianCoach, tool: str, args: Dict[str, Any]) -> str:
    """Call a tool and return the briefing for the model's context, source link kept."""
    res = client.call(tool, {k: v for k, v in args.items() if v is not None})
    return f"{res['report_markdown']}\n\nSource: {res['source']}"


def pydantic_model(name: str, schema: Dict[str, Any]) -> Any:
    """Build a pydantic model from a (flat-ish) JSON Schema object."""
    from typing import Literal, Union  # noqa: F401
    from pydantic import Field, create_model

    def to_type(s: Dict[str, Any]) -> Any:
        if "enum" in s:
            return Literal[tuple(s["enum"])]  # type: ignore[valid-type]
        t = s.get("type")
        if t == "string":
            return str
        if t == "integer":
            return int
        if t == "number":
            return float
        if t == "boolean":
            return bool
        if t == "array":
            return List[to_type(s["items"])] if "items" in s else list  # type: ignore[misc]
        if t == "object":
            ap = s.get("additionalProperties")
            return Dict[str, to_type(ap)] if isinstance(ap, dict) else dict  # type: ignore[misc]
        return Any

    required = set(schema.get("required", []))
    fields: Dict[str, Any] = {}
    for k, v in schema.get("properties", {}).items():
        typ = to_type(v)
        desc = v.get("description")
        if k in required:
            fields[k] = (typ, Field(..., description=desc))
        else:
            fields[k] = (Optional[typ], Field(None, description=desc))
    return create_model(name, **fields)
