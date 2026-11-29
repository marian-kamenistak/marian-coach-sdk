"""A LangChain agent that answers engineering-leadership questions with the marian-coach tools.

    pip install "marian-coach[langchain]" langgraph langchain-anthropic
    export ANTHROPIC_API_KEY=...
    python examples/langchain_agent.py "Should I fire, fix or invest in an underperformer?"
"""
import sys

from langchain_anthropic import ChatAnthropic
from langgraph.prebuilt import create_react_agent

from marian_coach.langchain import get_tools

tools = get_tools()  # one tool per API operation, built from the live OpenAPI spec
agent = create_react_agent(
    ChatAnthropic(model="claude-sonnet-4-5"),
    tools,
    prompt=(
        "You help engineering leaders. Use the tools for numbers and frameworks, "
        "never invent them. Show the Source link the tools return."
    ),
)

question = " ".join(sys.argv[1:]) or "I have an underperforming developer. How do I run the 1:1?"
result = agent.invoke({"messages": [("user", question)]})
print(result["messages"][-1].content)
