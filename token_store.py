"""Private local storage for the AI-Browser API token."""

import os
import secrets
import stat
import tempfile
from pathlib import Path
from typing import Optional, Union


TokenPath = Union[str, Path]


def default_token_path() -> Path:
    config_home = os.environ.get("XDG_CONFIG_HOME")
    base_dir = Path(config_home).expanduser() if config_home else Path.home() / ".config"
    if not base_dir.is_absolute():
        raise ValueError("XDG_CONFIG_HOME must be an absolute path.")
    return base_dir / "ai-browser" / "api-token"


def _validate_token(token: str) -> None:
    if not isinstance(token, str) or len(token) < 32 or token != token.strip():
        raise ValueError(
            "API token must contain at least 32 characters and no surrounding whitespace."
        )


def _prepare_directory(path: Path) -> None:
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if path.parent.is_symlink():
        raise ValueError("Token directory must not be a symbolic link.")
    os.chmod(path.parent, 0o700)


def _read_token(path: Path) -> str:
    if path.is_symlink():
        raise ValueError("API token must be stored in a regular file, not a symbolic link.")

    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    descriptor = os.open(path, flags)
    try:
        info = os.fstat(descriptor)
        if not stat.S_ISREG(info.st_mode):
            raise ValueError("API token must be stored in a regular file.")
        if hasattr(os, "getuid") and info.st_uid != os.getuid():
            raise ValueError("API token file must be owned by the current user.")
        os.fchmod(descriptor, 0o600)
        with os.fdopen(descriptor, "r", encoding="utf-8") as token_file:
            descriptor = -1
            token = token_file.read().strip()
    finally:
        if descriptor >= 0:
            os.close(descriptor)

    _validate_token(token)
    return token


def _create_token(path: Path, token: str) -> None:
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
    descriptor = os.open(path, flags, 0o600)
    with os.fdopen(descriptor, "w", encoding="utf-8") as token_file:
        token_file.write(token + "\n")
        token_file.flush()
        os.fsync(token_file.fileno())


def save_api_token(token: str, path: Optional[TokenPath] = None) -> Path:
    _validate_token(token)
    token_path = Path(path) if path is not None else default_token_path()
    _prepare_directory(token_path)

    descriptor, temporary_name = tempfile.mkstemp(
        prefix=".api-token-", dir=str(token_path.parent)
    )
    temporary_path = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as token_file:
            token_file.write(token + "\n")
            token_file.flush()
            os.fsync(token_file.fileno())
        os.replace(temporary_path, token_path)
    finally:
        temporary_path.unlink(missing_ok=True)

    return token_path


def load_or_create_token(
    path: Optional[TokenPath] = None, env_token: Optional[str] = None
) -> str:
    token_path = Path(path) if path is not None else default_token_path()
    _prepare_directory(token_path)

    try:
        return _read_token(token_path)
    except FileNotFoundError:
        pass

    initial_token = env_token if env_token is not None else os.environ.get(
        "AI_BROWSER_API_TOKEN", ""
    )
    token = initial_token if initial_token else secrets.token_urlsafe(32)
    _validate_token(token)
    try:
        _create_token(token_path, token)
    except FileExistsError:
        return _read_token(token_path)
    return token
