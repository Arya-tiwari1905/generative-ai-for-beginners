"""Local server-launch configuration validator with secret redaction.

Illustrates Lesson 14 (The Generative AI Application Lifecycle) by validating
operational launch configurations (command, argument array, and explicit
environment keys) and redacting environment values in the output report without
launching any subprocess or contacting external services.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

REDACTED_PLACEHOLDER = "***REDACTED***"

DEFAULT_FIXTURE: dict[str, Any] = {
    "command": "python3",
    "args": ["-m", "http.server", "8080"],
    "env": {
        "LOCAL_MODEL_ENDPOINT": "http://127.0.0.1:8080/v1",
        "MODEL_API_KEY": "demo-secret-key-not-real",
    },
}


class ConfigValidationError(ValueError):
    """Raised when a server-launch configuration violates the schema contract."""


def validate_launch_config_baseline(config: dict[str, Any]) -> dict[str, Any]:
    """Baseline monolithic validator and redactor for server-launch configs."""
    if not isinstance(config, dict):
        raise ConfigValidationError("Configuration must be a JSON object.")

    command = config.get("command")
    if not isinstance(command, str) or not command.strip():
        raise ConfigValidationError(
            "Missing or invalid 'command': expected a non-empty string."
        )

    if "args" not in config:
        raise ConfigValidationError(
            "Missing 'args': expected an argument array (list of strings)."
        )
    args = config["args"]
    if isinstance(args, str):
        raise ConfigValidationError(
            "Invalid 'args': expected an argument array (list of strings), not a single string."
        )
    if not isinstance(args, list):
        raise ConfigValidationError(
            "Invalid 'args': expected an argument array (list of strings)."
        )
    for idx, item in enumerate(args):
        if not isinstance(item, str):
            raise ConfigValidationError(
                f"Invalid 'args' item at index {idx}: expected a string."
            )

    env = config.get("env", {})
    if not isinstance(env, dict):
        raise ConfigValidationError(
            "Invalid 'env': expected a dictionary of explicit environment keys."
        )
    redacted_env: dict[str, str] = {}
    for key in sorted(env.keys()):
        value = env[key]
        if not isinstance(key, str) or not key.strip():
            raise ConfigValidationError(
                "Invalid 'env' key: environment key names must be non-empty strings."
            )
        if not isinstance(value, str):
            raise ConfigValidationError(
                f"Invalid 'env' value for '{key}': expected a string."
            )
        redacted_env[key] = REDACTED_PLACEHOLDER

    return {
        "status": "valid",
        "launched": False,
        "command": command.strip(),
        "args": list(args),
        "env": redacted_env,
        "env_keys": sorted(redacted_env.keys()),
    }


def redact_env_values(env: Any) -> tuple[dict[str, str], list[str]]:
    """Extracted responsibility: validate explicit env keys and redact values."""
    if not isinstance(env, dict):
        raise ConfigValidationError(
            "Invalid 'env': expected a dictionary of explicit environment keys."
        )

    redacted_env: dict[str, str] = {}
    for key in sorted(env.keys()):
        value = env[key]
        if not isinstance(key, str) or not key.strip():
            raise ConfigValidationError(
                "Invalid 'env' key: environment key names must be non-empty strings."
            )
        if not isinstance(value, str):
            raise ConfigValidationError(
                f"Invalid 'env' value for '{key}': expected a string."
            )
        redacted_env[key] = REDACTED_PLACEHOLDER

    return redacted_env, sorted(redacted_env.keys())


def validate_launch_config(config: dict[str, Any]) -> dict[str, Any]:
    """Validate a local server-launch config and return a redacted summary."""
    if not isinstance(config, dict):
        raise ConfigValidationError("Configuration must be a JSON object.")

    command = config.get("command")
    if not isinstance(command, str) or not command.strip():
        raise ConfigValidationError(
            "Missing or invalid 'command': expected a non-empty string."
        )

    if "args" not in config:
        raise ConfigValidationError(
            "Missing 'args': expected an argument array (list of strings)."
        )
    args = config["args"]
    if isinstance(args, str):
        raise ConfigValidationError(
            "Invalid 'args': expected an argument array (list of strings), not a single string."
        )
    if not isinstance(args, list):
        raise ConfigValidationError(
            "Invalid 'args': expected an argument array (list of strings)."
        )
    for idx, item in enumerate(args):
        if not isinstance(item, str):
            raise ConfigValidationError(
                f"Invalid 'args' item at index {idx}: expected a string."
            )

    redacted_env, env_keys = redact_env_values(config.get("env", {}))

    return {
        "status": "valid",
        "launched": False,
        "command": command.strip(),
        "args": list(args),
        "env": redacted_env,
        "env_keys": env_keys,
    }


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for validating a launch configuration without launching."""
    parser = argparse.ArgumentParser(
        description="Validate a local server-launch config and redact env values."
    )
    parser.add_argument(
        "--config",
        type=Path,
        help="Path to a JSON file containing the launch configuration.",
    )
    parser.add_argument(
        "--json",
        dest="raw_json",
        help="Inline JSON string containing the launch configuration.",
    )
    parsed = parser.parse_args(argv)

    try:
        if parsed.config is not None:
            config = json.loads(parsed.config.read_text(encoding="utf-8"))
        elif parsed.raw_json is not None:
            config = json.loads(parsed.raw_json)
        else:
            config = DEFAULT_FIXTURE

        summary = validate_launch_config(config)
    except (ConfigValidationError, json.JSONDecodeError, OSError) as exc:
        print(json.dumps({"status": "error", "error": str(exc)}), file=sys.stderr)
        return 1

    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
