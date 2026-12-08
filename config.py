"""Application configuration and SSH key resolution for AnsibleOps."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import paramiko
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / "ansibleops.db"

load_dotenv(BASE_DIR / ".env")


@dataclass(frozen=True)
class SSHResolution:
    """Resolved SSH connection parameters without exposing key material."""

    host: str
    port: int
    user: str
    key_path: Optional[str]
    key_source: str
    key_exists: bool


@dataclass(frozen=True)
class AppConfig:
    """Static and default runtime configuration loaded from environment."""

    flask_host: str = os.getenv("FLASK_HOST", "127.0.0.1")
    flask_port: int = int(os.getenv("FLASK_PORT", "5000"))
    flask_debug: bool = os.getenv("FLASK_DEBUG", "false").lower() == "true"

    control_node_host: str = os.getenv("CONTROL_NODE_HOST", "54.234.222.45")
    control_node_private_ip: str = os.getenv("CONTROL_NODE_PRIVATE_IP", "172.31.20.247")
    control_node_user: str = os.getenv("CONTROL_NODE_USER", "ubuntu")
    control_node_ssh_port: int = int(os.getenv("CONTROL_NODE_SSH_PORT", "22"))
    control_node_ssh_alias: str = os.getenv("CONTROL_NODE_SSH_ALIAS", "ansible-control")
    control_node_project_dir: str = os.getenv("CONTROL_NODE_PROJECT_DIR", "~/ansible-web-server")
    control_node_ssh_key_path: str = os.getenv("CONTROL_NODE_SSH_KEY_PATH", "").strip()

    managed_node_host: str = os.getenv("MANAGED_NODE_HOST", "54.160.240.25")
    managed_node_private_ip: str = os.getenv("MANAGED_NODE_PRIVATE_IP", "172.31.29.124")
    managed_node_alias: str = os.getenv("MANAGED_NODE_ALIAS", "web1")
    ansible_inventory: str = os.getenv("ANSIBLE_INVENTORY", "inventory.ini")
    ansible_group: str = os.getenv("ANSIBLE_GROUP", "webservers")
    website_url: str = os.getenv("WEBSITE_URL", "http://54.160.240.25")

    ssh_timeout_seconds: int = int(os.getenv("SSH_TIMEOUT_SECONDS", "12"))
    command_timeout_seconds: int = int(os.getenv("COMMAND_TIMEOUT_SECONDS", "120"))
    http_timeout_seconds: int = int(os.getenv("HTTP_TIMEOUT_SECONDS", "8"))
    auto_refresh_seconds: int = int(os.getenv("AUTO_REFRESH_SECONDS", "30"))


CONFIG = AppConfig()


def _lookup_ssh_config_entry(alias: str, host: str) -> Optional[dict]:
    """Read ~/.ssh/config safely and return matching host configuration if found."""
    ssh_config_path = Path.home() / ".ssh" / "config"
    if not ssh_config_path.is_file():
        return None

    ssh_config = paramiko.SSHConfig()
    with ssh_config_path.open("r", encoding="utf-8", errors="ignore") as handle:
        ssh_config.parse(handle)

    for candidate in (alias, host):
        if not candidate:
            continue
        parsed = ssh_config.lookup(candidate)
        if parsed.get("identityfile") or parsed.get("hostname") == host:
            return parsed
    return None


def resolve_ssh_connection(host_override: Optional[str] = None) -> SSHResolution:
    """Resolve Control Node SSH target and PEM key without ever exposing key contents."""
    host = (host_override or CONFIG.control_node_host).strip()
    port = CONFIG.control_node_ssh_port
    user = CONFIG.control_node_user

    if CONFIG.control_node_ssh_key_path:
        expanded = str(Path(CONFIG.control_node_ssh_key_path).expanduser())
        return SSHResolution(
            host=host,
            port=port,
            user=user,
            key_path=expanded,
            key_source="Environment (.env CONTROL_NODE_SSH_KEY_PATH)",
            key_exists=Path(expanded).is_file(),
        )

    entry = _lookup_ssh_config_entry(CONFIG.control_node_ssh_alias, CONFIG.control_node_host)
    if entry:
        resolved_user = entry.get("user", user)
        resolved_port = int(entry.get("port", port))
        identity_files = entry.get("identityfile", [])
        if identity_files:
            expanded = str(Path(identity_files[0]).expanduser())
            return SSHResolution(
                host=host,
                port=resolved_port,
                user=resolved_user,
                key_path=expanded,
                key_source=f"~/.ssh/config ({CONFIG.control_node_ssh_alias})",
                key_exists=Path(expanded).is_file(),
            )

    return SSHResolution(
        host=host,
        port=port,
        user=user,
        key_path=None,
        key_source="Not configured",
        key_exists=False,
    )
