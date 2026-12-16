import stat

import pytest

from token_store import default_token_path, load_or_create_token


def test_rejects_relative_xdg_config_home(monkeypatch):
    monkeypatch.setenv("XDG_CONFIG_HOME", "relative-config")

    with pytest.raises(ValueError, match="absolute path"):
        default_token_path()


def test_creates_private_token_and_config_directory(tmp_path):
    token_path = tmp_path / "ai-browser" / "api-token"

    token = load_or_create_token(token_path, env_token="")

    assert len(token) >= 32
    assert token_path.read_text().strip() == token
    assert stat.S_IMODE(token_path.stat().st_mode) == 0o600
    assert stat.S_IMODE(token_path.parent.stat().st_mode) == 0o700


def test_migrates_environment_token_once(tmp_path):
    token_path = tmp_path / "ai-browser" / "api-token"
    initial_token = "a" * 40

    assert load_or_create_token(token_path, env_token=initial_token) == initial_token
    assert load_or_create_token(token_path, env_token="b" * 40) == initial_token


def test_rejects_weak_environment_token_without_saving(tmp_path):
    token_path = tmp_path / "ai-browser" / "api-token"

    with pytest.raises(ValueError, match="32 characters"):
        load_or_create_token(token_path, env_token="weak")

    assert not token_path.exists()


def test_rejects_symlink_token_file(tmp_path):
    token_path = tmp_path / "ai-browser" / "api-token"
    token_path.parent.mkdir()
    target = tmp_path / "other-file"
    target.write_text("c" * 40)
    token_path.symlink_to(target)

    with pytest.raises(ValueError, match="regular file"):
        load_or_create_token(token_path, env_token="")
