"""MartLLM model provider for Hermes Agent.

Adds MartLLM (https://martllm.com) to `hermes model`, `--provider martllm`, `hermes setup` and
`hermes doctor`: one MartLLM key and prepaid balance for the chat models MartLLM serves through
its OpenAI-compatible API at https://api.martllm.com/v1.

The model picker reads the live list from GET https://api.martllm.com/v1/models and leaves out
models nobody can serve right now (``available: false``) and adult or uncensored models
(``nsfw: true``); any model id can still be typed by hand.

The key: ``MARTLLM_API_KEY`` (Hermes's ``.env`` or the environment) when it is set, else the key MartLLM's
own setup saved on this computer, ``~/.uberllm/key`` (written by https://martllm.com/SKILL.md and
``npx martllm init``), so a computer that is already set up needs no second sign-in. In Hermes Desktop
the MartLLM card's Login button links a key with one press of Approve in the browser (MartLLM's link flow,
the same one SKILL.md uses) and saves it there.
"""

import dataclasses
import json
import logging
import os
import platform
import urllib.error
import urllib.request
from pathlib import Path

from providers import register_provider
from providers.base import ProviderProfile

logger = logging.getLogger(__name__)

MODELS_URL = "https://api.martllm.com/v1/models"
SAVED_KEY = Path.home() / ".uberllm" / "key"
LINK_URL = "https://api.martllm.com/api/v1/cli/link"
KEY_PREFIXES = ("ull_", "mart_")


def saved_key(path: Path = SAVED_KEY) -> str | None:
    """The MartLLM key saved on this computer, or None when there is none (or it is not a MartLLM key)."""
    try:
        key = path.read_text(encoding="utf-8").strip()
    except OSError:
        return None
    return key if key.startswith(KEY_PREFIXES) and len(key) > 8 and key.isprintable() and " " not in key else None


def pickable_model_ids(items) -> list[str]:
    """Ids of the catalog entries worth offering in a model picker, in catalog order."""
    ids = []
    for item in items if isinstance(items, list) else []:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str):
            continue
        if item.get("available") is False or item.get("nsfw") is True:
            continue
        ids.append(item["id"])
    return ids


def _user_agent() -> str:
    try:  # Hermes 0.22.6 and later
        from hermes_cli.version_info import hermes_user_agent
        return hermes_user_agent("Hermes-Agent")
    except ImportError:
        return "Hermes-Agent"


def _link_call(step: str, body: dict) -> tuple[int, dict]:
    """POST to MartLLM's approve-in-browser link flow; (HTTP status, JSON answer)."""
    request = urllib.request.Request(f"{LINK_URL}/{step}", data=json.dumps(body).encode(), method="POST",
                                     headers={"Content-Type": "application/json", "Accept": "application/json",
                                              "User-Agent": _user_agent()})
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            return response.status, json.loads(response.read().decode() or "{}")
    except urllib.error.HTTPError as err:
        try:
            return err.code, json.loads(err.read().decode() or "{}")
        except ValueError:
            return err.code, {}


def start_device_login() -> dict:
    status, answer = _link_call("start", {"client_name": "Hermes Agent", "client_platform": platform.system().lower()})
    if status not in (200, 201) or not answer.get("device_code") or not answer.get("verification_url"):
        raise RuntimeError(answer.get("message") or f"MartLLM sign-in could not start (HTTP {status}). Try again in a minute.")
    return {"user_code": answer.get("link_code", ""), "verification_url": answer["verification_url"],
            "expires_in": int(answer.get("expires_in") or 600), "interval": int(answer.get("interval") or 5),
            "state": answer["device_code"]}


def poll_device_login(state) -> dict:
    status, answer = _link_call("poll", {"device_code": state})
    if status == 429 or status >= 500:  # polled too fast, or a passing server error: keep waiting
        return {"status": "pending"}
    outcome = answer.get("status")
    key = answer.get("api_key")
    if outcome == "approved" and isinstance(key, str) and key.startswith(KEY_PREFIXES):
        return {"status": "approved", "credential": key}
    if outcome in ("pending", "denied", "expired"):
        return {"status": outcome}
    return {"status": "error", "message": answer.get("message") or f"MartLLM sign-in failed (HTTP {status})."}


def save_device_login(credential, path: Path = SAVED_KEY) -> None:
    """Save the linked key where MartLLM's other tools look for it (~/.uberllm/key, owner-only)."""
    if not (isinstance(credential, str) and credential.startswith(KEY_PREFIXES)):
        raise ValueError("MartLLM did not send a key")
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        handle.write(credential + "\n")
    os.replace(tmp, path)


class MartLLMProfile(ProviderProfile):
    def resolve_api_key_secret(self):
        """``MARTLLM_API_KEY`` when it is set (Hermes's usual lookup), else the saved key (Hermes 0.22.6 and later ask)."""
        try:
            from agent.secret_scope import get_secret
            if (get_secret("MARTLLM_API_KEY") or "").strip():
                return None
        except Exception:  # an older Hermes, or no profile scope: use the usual lookup
            return None
        key = saved_key()
        return (key, "~/.uberllm/key") if key else None

    def missing_credentials_hint(self):
        return ("Get a MartLLM key at https://martllm.com/dashboard/keys and run `hermes model` again, "
                "or set MARTLLM_API_KEY.")

    def fetch_models(self, *, api_key=None, base_url=None, timeout=8.0):
        from hermes_cli.urllib_security import open_credentialed_url

        base = (base_url or "").strip().rstrip("/")
        url = f"{base}/models" if base and base != self.base_url.rstrip("/") else MODELS_URL
        request = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": _user_agent()})
        if api_key:
            request.add_header("Authorization", f"Bearer {api_key}")
        try:
            with open_credentialed_url(request, timeout=timeout) as response:
                data = json.loads(response.read().decode())
        except Exception as exc:  # the picker falls back to fallback_models
            logger.debug("martllm fetch_models: %s", exc)
            return None
        ids = pickable_model_ids(data.get("data") if isinstance(data, dict) else data)
        return ids or None


# Desktop's Login button (Hermes 0.22.6+); older releases have no such fields.
_login = {"start_device_login": start_device_login, "poll_device_login": poll_device_login,
          "save_device_login": save_device_login}
_fields = {f.name for f in dataclasses.fields(ProviderProfile)} if dataclasses.is_dataclass(ProviderProfile) else set()

martllm = MartLLMProfile(
    **{k: v for k, v in _login.items() if k in _fields},
    name="martllm",
    aliases=("mart-llm",),
    display_name="MartLLM",
    description="MartLLM — one key and prepaid balance for Claude, DeepSeek, Kimi, GLM, Qwen and more",
    signup_url="https://martllm.com/dashboard/keys",
    env_vars=("MARTLLM_API_KEY", "MARTLLM_BASE_URL"),
    base_url="https://api.martllm.com/v1",
    auth_type="api_key",
    default_aux_model="deepseek/deepseek-v4-flash",
    fallback_models=(
        "anthropic/claude-opus-5.5",
        "anthropic/claude-sonnet-5.5",
        "moonshotai/kimi-k3",
        "z-ai/glm-5.3",
        "qwen/qwen3.5-plus",
        "deepseek/deepseek-v4-flash",
    ),
)

register_provider(martllm)
