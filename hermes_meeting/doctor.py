"""Run user-facing health checks with `python -m hermes_meeting`."""

from __future__ import annotations

import sys
from dataclasses import dataclass

from . import __version__
from ._compat import PluginIncompatibleError, _verify_hermes_api


@dataclass
class CheckResult:
    name: str
    passed: bool
    message: str


@dataclass
class DoctorResult:
    checks: list[CheckResult]
    exit_code: int

    def render(self) -> str:
        lines = [f"hermes-meeting {__version__}", ""]
        for check in self.checks:
            mark = "OK" if check.passed else "FAIL"
            lines.append(f"[{mark}] {check.name}: {check.message}")
        return "\n".join(lines)


def _collect_status():
    return _verify_hermes_api()


def run_doctor() -> DoctorResult:
    checks: list[CheckResult] = []
    try:
        status = _collect_status()
        checks.append(
            CheckResult(
                "Hermes API compatibility",
                True,
                f"Hermes {status.hermes_version}, Bolt {status.bolt_version}, "
                f"native hooks={'yes' if status.native_hooks_present else 'monkey-patched'}",
            )
        )
        for note in status.notes:
            checks.append(CheckResult("Note", True, note))
        return DoctorResult(checks=checks, exit_code=0)
    except PluginIncompatibleError as error:
        checks.append(CheckResult("Hermes API compatibility", False, f"incompatible: {error}"))
        return DoctorResult(checks=checks, exit_code=1)


def main() -> int:
    result = run_doctor()
    print(result.render())
    return result.exit_code


if __name__ == "__main__":
    sys.exit(main())
