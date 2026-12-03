
import asyncio

from backend.agents.openhands_agent import run_coding_task
from backend.evaluation.evaluation_service import evaluate_project
from backend.models.task import TaskResponse


async def execute_task(task: TaskResponse) -> dict:
    """
    Generate code using OpenHands and independently evaluate it.
    """

    prompt = f"""
You are a senior Python software engineer.

Your responsibility is to implement the assignment, create
meaningful automated tests, execute those tests, and repair
any failures before finishing.

ASSIGNMENT
===========

Title:
{task.title}

Description:
{task.description}

Programming language:
{task.programming_language}

IMPLEMENTATION REQUIREMENTS
===========================

1. Read the complete assignment carefully.
2. Implement every requested feature.
3. Use clear function names and descriptive docstrings.
4. Use appropriate Python project structure.
5. Handle invalid inputs and edge cases where required.
6. Keep all generated files inside your assigned workspace.

TESTING REQUIREMENTS
====================

1. Create pytest tests for every implemented function.
2. Import the actual functions from the implementation module.

   Example:
   from calculator import add, subtract, multiply, divide

3. NEVER test only raw arithmetic expressions.
4. Test normal inputs and relevant edge cases.
5. Test expected exceptions using pytest.raises().
6. Run pytest from the workspace root.
7. Read the complete test output.
8. If any test fails, fix the implementation or tests.
9. Run pytest again after making corrections.
10. Do not claim success unless the actual test command passes.

FINAL VERIFICATION
==================

Before finishing:

- Confirm all required source files exist.
- Confirm all required test files exist.
- Confirm tests import the implementation correctly.
- Confirm pytest reports zero failures.
- Create a README with installation and usage instructions
  if documentation is requested.
- Report any incomplete requirements honestly.

IMPORTANT:
A test that passes without calling the actual implementation
does not count as a valid implementation test.

Do not fabricate test results.
Do not claim files exist unless you created them.
Do not modify files outside your assigned workspace.

Your final response should summarize:
1. Files created.
2. Features implemented.
3. Tests executed and their actual results.
4. Any remaining limitations.
"""

    agent_result = await run_coding_task(prompt)

    workspace = agent_result["workspace"]

    if agent_result["status"] != "finished":
        raise RuntimeError(
            f"OpenHands did not finish successfully: "
            f"{agent_result['status']}"
        )

    evaluation = await asyncio.to_thread(
        evaluate_project,
        task.id,
        workspace,
    )

    return {
        "task_id": task.id,
        "agent": agent_result,
        "evaluation": evaluation.model_dump(mode="json"),
    }
