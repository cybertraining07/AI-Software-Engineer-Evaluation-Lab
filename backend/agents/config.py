
import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass
class AgentConfig:
    provider: str = "openhands"
    model: str = ""
    api_key: str = ""
    base_url: str = ""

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

        if self.provider not in {"openhands", "ollama"}:
            raise ValueError(
                f"Unsupported provider: {self.provider}"
            )

        if self.provider == "ollama":
            if not self.model:
                raise ValueError("LLM_MODEL is required")

            if not self.base_url:
                raise ValueError("LLM_BASE_URL is required")

            if not self.base_url.startswith(("http://", "https://")):
                raise ValueError("Invalid LLM_BASE_URL")

    @property
    def sdk_model(self) -> str:
        if self.provider == "ollama":
            return f"ollama_chat/{self.model}"

        return self.model


def load_agent_config() -> AgentConfig:
    config = AgentConfig(
        provider=os.getenv(
            "AGENT_PROVIDER", "openhands"
        ).strip().lower(),

        model=os.getenv(
            "AGENT_MODEL",
            os.getenv("LLM_MODEL", ""),
        ).strip(),

        api_key=os.getenv("LLM_API_KEY", "").strip(),

        base_url=os.getenv(
            "LLM_BASE_URL", ""
        ).strip().rstrip("/"),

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
