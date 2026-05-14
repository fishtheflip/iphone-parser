from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal


ActionName = Literal["tap", "swipe", "scroll", "passcode", "type", "key", "wait", "screenshot"]


@dataclass(frozen=True)
class Step:
    action: ActionName
    data: dict[str, Any]


@dataclass(frozen=True)
class Scenario:
    name: str
    steps: list[Step]
    step_delay_seconds: float | None = None


class ScenarioError(ValueError):
    pass


def load_scenario(path: Path) -> Scenario:
    with path.open("r", encoding="utf-8") as file:
        payload = json.load(file)
    return parse_scenario(payload, source=path)


def parse_scenario(payload: dict[str, Any], source: Path | None = None) -> Scenario:
    name = str(payload.get("name") or source or "Untitled scenario")
    step_delay_seconds = None
    if "step_delay_seconds" in payload:
        value = payload["step_delay_seconds"]
        if not isinstance(value, int | float) or value < 0:
            raise ScenarioError("'step_delay_seconds' must be a non-negative number")
        step_delay_seconds = float(value)

    raw_steps = payload.get("steps")
    if not isinstance(raw_steps, list) or not raw_steps:
        raise ScenarioError("Scenario must contain a non-empty 'steps' array")

    steps = [parse_step(index, raw_step) for index, raw_step in enumerate(raw_steps, start=1)]
    return Scenario(name=name, steps=steps, step_delay_seconds=step_delay_seconds)


def parse_step(index: int, payload: Any) -> Step:
    if not isinstance(payload, dict):
        raise ScenarioError(f"Step {index} must be an object")

    action = payload.get("action")
    if action not in {"tap", "swipe", "scroll", "passcode", "type", "key", "wait", "screenshot"}:
        raise ScenarioError(f"Step {index} has unsupported action '{action}'")

    if action == "tap":
        require_number(index, payload, "x", minimum=0.0, maximum=1.0)
        require_number(index, payload, "y", minimum=0.0, maximum=1.0)
    elif action == "swipe":
        require_number(index, payload, "from_x", minimum=0.0, maximum=1.0)
        require_number(index, payload, "from_y", minimum=0.0, maximum=1.0)
        require_number(index, payload, "to_x", minimum=0.0, maximum=1.0)
        require_number(index, payload, "to_y", minimum=0.0, maximum=1.0)
    elif action == "scroll":
        direction = payload.get("direction")
        if direction not in {"up", "down", "left", "right"}:
            raise ScenarioError(f"Step {index} field 'direction' must be up, down, left, or right")
        if "amount" in payload:
            require_number(index, payload, "amount", minimum=0.1, maximum=0.9)
    elif action == "passcode":
        if "code" not in payload and "env" not in payload:
            raise ScenarioError(f"Step {index} requires 'code' or 'env'")
        if "code" in payload:
            require_string(index, payload, "code")
        if "env" in payload:
            require_string(index, payload, "env")
    elif action == "type":
        require_string(index, payload, "text")
    elif action == "key":
        require_string(index, payload, "key")
    elif action == "wait":
        require_number(index, payload, "seconds", minimum=0.0)
    elif action == "screenshot":
        require_string(index, payload, "path")

    return Step(action=action, data=payload)


def require_string(index: int, payload: dict[str, Any], key: str) -> None:
    if not isinstance(payload.get(key), str) or not payload[key]:
        raise ScenarioError(f"Step {index} requires a non-empty string '{key}'")


def require_number(
    index: int,
    payload: dict[str, Any],
    key: str,
    minimum: float | None = None,
    maximum: float | None = None,
) -> None:
    value = payload.get(key)
    if not isinstance(value, int | float):
        raise ScenarioError(f"Step {index} requires numeric '{key}'")
    if minimum is not None and value < minimum:
        raise ScenarioError(f"Step {index} field '{key}' must be >= {minimum}")
    if maximum is not None and value > maximum:
        raise ScenarioError(f"Step {index} field '{key}' must be <= {maximum}")
