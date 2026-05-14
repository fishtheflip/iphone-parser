from __future__ import annotations

import argparse
import sys
from pathlib import Path

from phone_automation import __version__, macos
from phone_automation.runner import Runner
from phone_automation.scenario import ScenarioError, Step, load_scenario


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    app_names = tuple(args.app) if args.app else macos.DEFAULT_APP_NAMES

    try:
        if args.command == "doctor":
            return run_doctor(app_names)

        if args.command == "locate":
            bounds = macos.get_window_bounds(app_names)
            print(
                f"{bounds.app_name}: x={bounds.x}, y={bounds.y}, "
                f"width={bounds.width}, height={bounds.height}"
            )
            return 0

        if args.command == "screenshot":
            bounds = macos.get_window_bounds(app_names)
            saved = macos.screenshot(bounds, Path(args.path))
            print(f"Saved {saved}")
            return 0

        if args.command == "unlock":
            bounds = macos.get_window_bounds(app_names)
            macos.activate_window(bounds.app_name)
            step_data = {"action": "passcode", "delay": args.delay}
            if args.code:
                step_data["code"] = args.code
            else:
                step_data["env"] = args.env
            runner = Runner(app_names=app_names, base_dir=Path.cwd())
            runner.enter_passcode(Step(action="passcode", data=step_data), bounds)
            print(f"Unlocked via {bounds.app_name}")
            if args.screenshot:
                saved = macos.screenshot(bounds, Path(args.screenshot))
                print(f"Saved {saved}")
            return 0

        if args.command == "run":
            scenario_path = Path(args.scenario)
            scenario = load_scenario(scenario_path)
            runner = Runner(
                app_names=app_names,
                base_dir=scenario_path.resolve().parent,
                dry_run=args.dry_run,
                step_delay_seconds=args.step_delay,
            )
            runner.run(scenario)
            return 0

    except (macos.MacAutomationError, ScenarioError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    parser.print_help()
    return 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="phone-auto",
        description="Automate iPhone Mirroring window actions on macOS.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")

    subparsers = parser.add_subparsers(dest="command", required=True)

    doctor = subparsers.add_parser("doctor", help="Check local macOS automation readiness")
    add_app_argument(doctor)

    locate = subparsers.add_parser("locate", help="Find the iPhone Mirroring window")
    add_app_argument(locate)

    screenshot = subparsers.add_parser("screenshot", help="Save a screenshot of the phone window")
    screenshot.add_argument("path", help="Output PNG path")
    add_app_argument(screenshot)

    unlock = subparsers.add_parser("unlock", help="Activate the phone window and enter the passcode")
    unlock.add_argument(
        "--env",
        default="PHONE_PASSCODE",
        help="Environment variable containing the passcode. Defaults to PHONE_PASSCODE.",
    )
    unlock.add_argument(
        "--code",
        default=None,
        help="Passcode value. Prefer --env for normal use so secrets are not stored in shell history.",
    )
    unlock.add_argument(
        "--delay",
        type=float,
        default=0.15,
        help="Seconds to wait between digit taps.",
    )
    unlock.add_argument(
        "--screenshot",
        default=None,
        help="Optional output PNG path to capture after unlocking.",
    )
    add_app_argument(unlock)

    run = subparsers.add_parser("run", help="Run a JSON scenario")
    run.add_argument("scenario", help="Path to a scenario JSON file")
    run.add_argument("--dry-run", action="store_true", help="Validate and print steps without actions")
    run.add_argument(
        "--step-delay",
        type=float,
        default=None,
        help="Seconds to wait after each action. Defaults to scenario value or 1.5.",
    )
    add_app_argument(run)

    return parser


def run_doctor(app_names: tuple[str, ...]) -> int:
    ok = True
    for command in ("osascript", "screencapture"):
        available = macos.has_command(command)
        print(f"{'ok' if available else 'missing'}: {command}")
        ok = ok and available

    try:
        bounds = macos.get_window_bounds(app_names)
    except macos.MacAutomationError as error:
        print(f"window: not found ({error})")
        ok = False
    else:
        print(
            f"window: {bounds.app_name} at x={bounds.x}, y={bounds.y}, "
            f"width={bounds.width}, height={bounds.height}"
        )

    if not ok:
        print(
            "Grant Accessibility and Screen Recording permissions to the terminal app, "
            "then open iPhone Mirroring and run doctor again."
        )
        return 1
    return 0


def add_app_argument(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--app",
        action="append",
        help="macOS process name to search. Can be passed multiple times.",
    )


if __name__ == "__main__":
    raise SystemExit(main())
