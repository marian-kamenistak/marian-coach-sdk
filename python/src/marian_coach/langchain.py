"""LangChain tools for the engineering-leadership API: one StructuredTool per OpenAPI operation.

    pip install "marian-coach[langchain]"
    from marian_coach.langchain import get_tools
    tools = get_tools()
"""
from typing import Any, Dict, List, Optional

from ._schema import operations, run_tool
from .client import MarianCoach

try:
    from langchain_core.tools import StructuredTool
except ImportError as e:  # pragma: no cover
    raise ImportError('Install the extra: pip install "marian-coach[langchain]"') from e


def get_tools(client: Optional[MarianCoach] = None, spec: Optional[Dict[str, Any]] = None) -> List[StructuredTool]:
    """Build tools from the live spec, so new API tools appear without a package update.

    Each tool returns the markdown briefing plus the `Source:` link, ready for the model.
    """
    client = client or MarianCoach(client="langchain")
    tools = []
    for tool_id, description, schema in operations(client, spec):
        def _run(_id: str = tool_id, **kwargs: Any) -> str:
            return run_tool(client, _id, kwargs)

        tools.append(StructuredTool.from_function(func=_run, name=tool_id, description=description, args_schema=schema, infer_schema=False))
    return tools
