from __future__ import annotations

import os
import time
from pathlib import Path

from phone_automation import macos
from phone_automation.scenario import Scenario, Step


class Runner:
    def __init__(
        self,
        app_names: tuple[str, ...],
        base_dir: Path,
        dry_run: bool = False,
        step_delay_seconds: float | None = None,
    ) -> None:
        self.app_names = app_names
        self.base_dir = base_dir
        self.dry_run = dry_run
        self.step_delay_seconds = step_delay_seconds

    def run(self, scenario: Scenario) -> None:
        step_delay = self.resolve_step_delay(scenario)
        if self.dry_run:
            print(
                f"Validated '{scenario.name}' with {len(scenario.steps)} steps "
                f"(step delay: {step_delay}s)"
            )
            for index, step in enumerate(scenario.steps, start=1):
                print(f"{index}. {step.action}")
            return

        bounds = macos.get_window_bounds(self.app_names)
        print(
            f"Running '{scenario.name}' against {bounds.app_name}: "
            f"{bounds.width}x{bounds.height}+{bounds.x}+{bounds.y}"
        )
        macos.activate_window(bounds.app_name)

        for index, step in enumerate(scenario.steps, start=1):
            self.run_step(index, step, bounds)
            if index < len(scenario.steps) and step_delay > 0:
                time.sleep(step_delay)

    def run_step(self, index: int, step: Step, bounds: macos.WindowBounds) -> None:
        print(f"{index}. {step.action}")

        if step.action == "tap":
            x, y = bounds.point(float(step.data["x"]), float(step.data["y"]))
            macos.click(x, y)
        elif step.action == "swipe":
            start_x, start_y = bounds.point(float(step.data["from_x"]), float(step.data["from_y"]))
            end_x, end_y = bounds.point(float(step.data["to_x"]), float(step.data["to_y"]))
            macos.drag(start_x, start_y, end_x, end_y)
        elif step.action == "scroll":
            self.scroll(step, bounds)
        elif step.action == "passcode":
            self.enter_passcode(step, bounds)
        elif step.action == "type":
            macos.type_text(str(step.data["text"]))
        elif step.action == "key":
            macos.press_key(str(step.data["key"]))
        elif step.action == "wait":
            time.sleep(float(step.data["seconds"]))
        elif step.action == "screenshot":
            path = self.resolve_path(str(step.data["path"]))
            macos.screenshot(bounds, path)
            print(f"   saved {path}")

    def resolve_path(self, path: str) -> Path:
        candidate = Path(path)
        if candidate.is_absolute():
            return candidate
        return self.base_dir / candidate

    def resolve_step_delay(self, scenario: Scenario) -> float:
        if self.step_delay_seconds is not None:
            return self.step_delay_seconds
        if scenario.step_delay_seconds is not None:
            return scenario.step_delay_seconds
        return 1.5

    def scroll(self, step: Step, bounds: macos.WindowBounds) -> None:
        direction = str(step.data["direction"])
        amount = float(step.data.get("amount", 0.55))
        center_x = 0.5
        center_y = 0.5

        if direction == "down":
            start = (center_x, center_y + amount / 2)
            end = (center_x, center_y - amount / 2)
        elif direction == "up":
            start = (center_x, center_y - amount / 2)
            end = (center_x, center_y + amount / 2)
        elif direction == "left":
            start = (center_x + amount / 2, center_y)
            end = (center_x - amount / 2, center_y)
        else:
            start = (center_x - amount / 2, center_y)
            end = (center_x + amount / 2, center_y)

        start_x, start_y = bounds.point(*start)
        end_x, end_y = bounds.point(*end)
        macos.drag(start_x, start_y, end_x, end_y)

    def enter_passcode(self, step: Step, bounds: macos.WindowBounds) -> None:
        code = str(step.data.get("code") or "")
        env_name = step.data.get("env")
        if env_name:
            code = os.environ.get(str(env_name), "")
        if not code.isdigit():
            raise macos.MacAutomationError("Passcode must contain digits only")

        delay = float(step.data.get("delay", 0.12))
        keypad = {
            "1": (0.28, 0.45),
            "2": (0.50, 0.45),
            "3": (0.72, 0.45),
            "4": (0.28, 0.57),
            "5": (0.50, 0.57),
            "6": (0.72, 0.57),
            "7": (0.28, 0.69),
            "8": (0.50, 0.69),
            "9": (0.72, 0.69),
            "0": (0.50, 0.82),
        }
        for digit in code:
            x, y = bounds.point(*keypad[digit])
            macos.click(x, y)
            time.sleep(delay)
