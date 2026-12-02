"""LOVE FOR AIDINAI — terminal animation entry point."""

from __future__ import annotations

import sys

from animation import Animation


def main() -> int:
    try:
        from colorama import just_fix_windows_console
        from rich.console import Console
    except ImportError as error:
        print(
            "Не найдены зависимости. Установите их командой: "
            "python -m pip install -r requirements.txt",
            file=sys.stderr,
        )
        return 1

    just_fix_windows_console()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    try:
        Animation(Console(highlight=False, soft_wrap=True)).run()
    except KeyboardInterrupt:
        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
