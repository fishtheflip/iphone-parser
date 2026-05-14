from __future__ import annotations

import json
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path


DEFAULT_APP_NAMES = ("iPhone Mirroring", "Видеоповтор iPhone")


@dataclass(frozen=True)
class WindowBounds:
    x: int
    y: int
    width: int
    height: int
    app_name: str

    def point(self, relative_x: float, relative_y: float) -> tuple[int, int]:
        return (
            round(self.x + self.width * relative_x),
            round(self.y + self.height * relative_y),
        )


class MacAutomationError(RuntimeError):
    pass


def has_command(command: str) -> bool:
    return shutil.which(command) is not None


def run_osascript(script: str) -> str:
    completed = subprocess.run(
        ["osascript", "-e", script],
        check=False,
        capture_output=True,
        text=True,
    )
    if completed.returncode != 0:
        message = completed.stderr.strip() or completed.stdout.strip()
        raise MacAutomationError(message or "osascript failed")
    return completed.stdout.strip()


def _json_string(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def get_window_bounds(app_names: tuple[str, ...] = DEFAULT_APP_NAMES) -> WindowBounds:
    quoted_names = ", ".join(_json_string(name) for name in app_names)
    script = f"""
set candidateNames to {{{quoted_names}}}
tell application "System Events"
  repeat with appName in candidateNames
    if exists process (appName as text) then
      tell process (appName as text)
        if count of windows is greater than 0 then
          set windowPosition to position of window 1
          set windowSize to size of window 1
          set output to "{{\"x\":" & (item 1 of windowPosition) & ",\"y\":" & (item 2 of windowPosition) & ",\"width\":" & (item 1 of windowSize) & ",\"height\":" & (item 2 of windowSize) & ",\"app_name\":\"" & (appName as text) & "\"}}"
          return output
        end if
      end tell
    end if
  end repeat
end tell
error "Could not find iPhone Mirroring window. Open the app or pass --app with its localized process name."
"""
    raw = run_osascript(script)
    data = json.loads(raw)
    return WindowBounds(
        x=int(data["x"]),
        y=int(data["y"]),
        width=int(data["width"]),
        height=int(data["height"]),
        app_name=str(data["app_name"]),
    )


def activate_window(app_name: str) -> None:
    script = f"""
tell application "System Events"
  tell process {_json_string(app_name)}
    set frontmost to true
    if count of windows is greater than 0 then
      perform action "AXRaise" of window 1
    end if
  end tell
end tell
"""
    run_osascript(script)


def click(x: int, y: int) -> None:
    script = f"""
tell application "System Events"
  click at {{{x}, {y}}}
end tell
"""
    run_osascript(script)


def drag(start_x: int, start_y: int, end_x: int, end_y: int) -> None:
    script = f"""
tell application "System Events"
  drag from {{{start_x}, {start_y}}} to {{{end_x}, {end_y}}}
end tell
"""
    run_osascript(script)


def type_text(text: str) -> None:
    script = f"""
tell application "System Events"
  keystroke {_json_string(text)}
end tell
"""
    run_osascript(script)


def press_key(key: str) -> None:
    script = f"""
tell application "System Events"
  key code {key_code(key)}
end tell
"""
    run_osascript(script)


def key_code(key: str) -> int:
    codes = {
        "return": 36,
        "enter": 36,
        "escape": 53,
        "tab": 48,
        "space": 49,
        "delete": 51,
        "backspace": 51,
        "left": 123,
        "right": 124,
        "down": 125,
        "up": 126,
    }
    normalized = key.lower().strip()
    if normalized not in codes:
        supported = ", ".join(sorted(codes))
        raise MacAutomationError(f"Unsupported key '{key}'. Supported keys: {supported}")
    return codes[normalized]


def screenshot(bounds: WindowBounds, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    rect = f"{bounds.x},{bounds.y},{bounds.width},{bounds.height}"
    completed = subprocess.run(
        ["screencapture", "-x", "-R", rect, str(path)],
        check=False,
        capture_output=True,
        text=True,
    )
    if completed.returncode != 0:
        message = completed.stderr.strip() or completed.stdout.strip()
        raise MacAutomationError(message or "screencapture failed")
    return path
