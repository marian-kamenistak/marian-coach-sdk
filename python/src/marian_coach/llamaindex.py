"""LlamaIndex FunctionTools for the engineering-leadership API, one per OpenAPI operation.

    pip install "marian-coach[llamaindex]"
    from marian_coach.llamaindex import get_tools
    tools = get_tools()
"""
from typing import Any, Dict, List, Optional

from ._schema import operations, pydantic_model, run_tool
from .client import MarianCoach

try:
    from llama_index.core.tools import FunctionTool
except ImportError as e:  # pragma: no cover
    raise ImportError('Install the extra: pip install "marian-coach[llamaindex]"') from e


def get_tools(client: Optional[MarianCoach] = None, spec: Optional[Dict[str, Any]] = None) -> List[FunctionTool]:
    """Build tools from the live spec, so new API tools appear without a package update."""
    client = client or MarianCoach(client="llamaindex")
    tools = []
    for tool_id, description, schema in operations(client, spec):
        def _run(_id: str = tool_id, **kwargs: Any) -> str:
            return run_tool(client, _id, kwargs)

        tools.append(FunctionTool.from_defaults(fn=_run, name=tool_id, description=description, fn_schema=pydantic_model(tool_id, schema)))
    return tools
