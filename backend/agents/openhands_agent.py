
import asyncio
from pathlib import Path
from uuid import uuid4

from openhands.sdk import Agent, LLM, LocalConversation
from openhands.tools.preset.default import get_default_tools

from backend.agents.config import load_agent_config


def create_agent():
    """Initialize the OpenHands coding agent."""

    config = load_agent_config()

    llm = LLM(
        model=config.sdk_model,
        api_key=config.api_key,
        base_url=config.base_url,
        usage_id="evaluation-lab-agent",
        native_tool_calling=True,
        reasoning_effort="low",
        litellm_extra_body={
            "think": False,
        },
    )

    tools = get_default_tools(enable_browser=False)

    agent = Agent(
        llm=llm,
        tools=tools,
    )

    return agent, config


async def run_coding_task(task: str) -> dict:
    """Run a coding task in a dedicated workspace."""

    agent, config = create_agent()

    workspace_base = Path(config.workspace_base).resolve()
    workspace_base.mkdir(parents=True, exist_ok=True)

    workspace = workspace_base / f"task-{uuid4().hex[:8]}"
    workspace.mkdir(parents=True, exist_ok=False)

    conversation = LocalConversation(
        agent=agent,
        workspace=workspace,
        max_iteration_per_run=config.max_iterations,
        delete_on_close=False,
    )

    try:
        conversation.send_message(task)

        await asyncio.wait_for(
            conversation.arun(),
            timeout=config.timeout_seconds,
        )

        state = conversation.state

        execution_status = getattr(
            state,
            "execution_status",
            None,
        )

        status = getattr(
            execution_status,
            "value",
            str(execution_status),
        )

        return {
            "workspace": str(workspace),
            "status": status,
            "files": [
                str(path.relative_to(workspace))
                for path in workspace.rglob("*")
                if path.is_file()
            ],
        }

    finally:
        conversation.close()


if __name__ == "__main__":

    test_task = """
    Create a Python file named hello_agent.py.

    The file must contain a function named main().

    When executed, it must print exactly:

    Hello from the OpenHands coding agent!

    After creating the file, execute it using Python.
    """

    try:
        result = asyncio.run(
            run_coding_task(test_task)
        )

        print("\n========== CODING AGENT RESULT ==========")
        print("Execution status:", result["status"])
        print("Workspace:", result["workspace"])
        print("Created files:")

        for filename in result["files"]:
            print("-", filename)

        print("=========================================")

    except asyncio.TimeoutError:
        print("\nERROR: Coding agent timed out.")

    except KeyboardInterrupt:
        print("\nCoding agent interrupted by user.")

    except Exception as error:
        print("\nCODING AGENT ERROR:")
        print(type(error).__name__, str(error))
        raise
