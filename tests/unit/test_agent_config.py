
import pytest

from backend.agents.config import AgentConfig, load_agent_config


def test_default_agent_config_is_valid(monkeypatch):
    """Test defaults independently of the local .env file."""

    monkeypatch.delenv("AGENT_PROVIDER", raising=False)
    monkeypatch.delenv("AGENT_MAX_ITERATIONS", raising=False)
    monkeypatch.delenv("AGENT_TIMEOUT_SECONDS", raising=False)

    config = load_agent_config()

    assert config.provider == "openhands"
    assert config.max_iterations == 20
    assert config.timeout_seconds == 600


def test_ollama_agent_config_is_valid(monkeypatch):
    """Test loading the configured local Ollama provider."""

    monkeypatch.setenv("AGENT_PROVIDER", "ollama")
    monkeypatch.setenv("LLM_MODEL", "qwen3:4b-openhands")
    monkeypatch.setenv("LLM_API_KEY", "ollama")
    monkeypatch.setenv(
        "LLM_BASE_URL",
        "http://192.168.160.1:11434",
    )

    config = load_agent_config()

    assert config.provider == "ollama"
    assert config.model == "qwen3:4b-openhands"
    assert config.sdk_model == "ollama_chat/qwen3:4b-openhands"
    assert config.api_key == "ollama"
    assert config.base_url == "http://192.168.160.1:11434"


def test_rejects_zero_max_iterations():
    config = AgentConfig(max_iterations=0)

    with pytest.raises(ValueError, match="max_iterations"):
        config.validate()


def test_rejects_zero_timeout():
    config = AgentConfig(timeout_seconds=0)

    with pytest.raises(ValueError, match="timeout_seconds"):
        config.validate()


def test_rejects_empty_workspace():
    config = AgentConfig(workspace_base="   ")

    with pytest.raises(ValueError, match="workspace_base"):
        config.validate()


def test_loader_rejects_invalid_environment(monkeypatch):
    monkeypatch.setenv("AGENT_MAX_ITERATIONS", "0")

    with pytest.raises(ValueError, match="max_iterations"):
        load_agent_config()
