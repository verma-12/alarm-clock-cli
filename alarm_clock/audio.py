from __future__ import annotations

import subprocess
import sys


def play_alert(label: str, repeat: int = 3) -> None:
    """Play a terminal alert. Uses macOS afplay when available, else terminal bell."""
    for _ in range(repeat):
        sys.stdout.write("\a")
        sys.stdout.flush()
        _play_macos_sound()


def _play_macos_sound() -> bool:
    if sys.platform != "darwin":
        return False
    try:
        subprocess.run(
            ["afplay", "/System/Library/Sounds/Ping.aiff"],
            check=False,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=2,
        )
        return True
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False
