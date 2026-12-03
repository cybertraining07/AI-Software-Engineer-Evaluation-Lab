import pytest

from backend.agents.config import AgentConfig, load_agent_config


def test_default_agent_config_is_valid():
    config = load_agent_config()

    assert config.provider == "openhands"
    assert config.max_iterations == 20
    assert config.timeout_seconds == 600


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
