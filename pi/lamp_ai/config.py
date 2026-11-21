"""Configuration loading: TOML config file + secrets env file."""
from __future__ import annotations

import os
import tomllib
from pathlib import Path

PKG_DIR = Path(__file__).resolve().parent
ROOT_DIR = PKG_DIR.parent
DEFAULT_CONFIG = Path("/etc/lamp-ai/lamp-ai.toml")
DEFAULT_SECRETS = Path("/etc/lamp-ai/secrets.env")


def load_secrets(path: Path) -> None:
    """Load KEY=VALUE lines into os.environ (existing env vars win)."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key, value = key.strip(), value.strip().strip('"').strip("'")
        if value and key not in os.environ:
            os.environ[key] = value


def load_config(path: str | os.PathLike | None = None) -> dict:
    candidates = [path, os.environ.get("LAMP_AI_CONFIG"), DEFAULT_CONFIG,
                  ROOT_DIR / "config" / "lamp-ai.toml"]
    for cand in candidates:
        if cand and Path(cand).exists():
            cfg_path = Path(cand)
            break
    else:
        raise FileNotFoundError("lamp-ai.toml not found")
    cfg = tomllib.loads(cfg_path.read_text(encoding="utf-8"))
    cfg["_path"] = str(cfg_path)
    load_secrets(Path(os.environ.get("LAMP_AI_SECRETS", DEFAULT_SECRETS)))
    if os.environ.get("LAMP_AI_DATA"):
        cfg.setdefault("general", {})["data_dir"] = os.environ["LAMP_AI_DATA"]
    return cfg


def section(cfg: dict, name: str) -> dict:
    return cfg.get(name) or {}
