import os

from dataclasses import dataclass


@dataclass
class AgentConfig:
    provider: str = "openhands"
    model: str = ""
    api_key: str = ""
    workspace_base: str = "./agent_workspaces"
    max_iterations: int = 20
    timeout_seconds: int = 600

    def validate(self) -> None:
        if self.max_iterations < 1:
            raise ValueError("max_iterations must be at least 1")

        if self.timeout_seconds < 1:
            raise ValueError("timeout_seconds must be at least 1")

        if not self.workspace_base.strip():
            raise ValueError("workspace_base cannot be empty")


def load_agent_config() -> AgentConfig:
    config = AgentConfig(
        provider=os.getenv("AGENT_PROVIDER", "openhands"),
        model=os.getenv("AGENT_MODEL", ""),
        api_key=os.getenv("LLM_API_KEY", ""),
        workspace_base=os.getenv(
            "AGENT_WORKSPACE_BASE",
            "./agent_workspaces",
        ),
        max_iterations=int(
            os.getenv("AGENT_MAX_ITERATIONS", "20")
        ),
        timeout_seconds=int(
            os.getenv("AGENT_TIMEOUT_SECONDS", "600")
        ),
    )

    config.validate()
    return config
