from __future__ import annotations

from pathlib import Path
import logging
import os

# ═══════════════════════════════════════════════════════════════
# LOGGING & STATE DIRECTORY
# ═══════════════════════════════════════════════════════════════


def _okey_state_dir() -> Path:
    """XDG state dir (never pollute CWD / PyInstaller extract)."""
    base = os.environ.get("XDG_STATE_HOME")
    if base:
        d = Path(base) / "okey"
    else:
        d = Path.home() / ".local" / "state" / "okey"
    try:
        d.mkdir(parents=True, exist_ok=True)
    except Exception:
        d = Path("/tmp") / "okey_state"
        d.mkdir(parents=True, exist_ok=True)
    return d

LOG_DIR = _okey_state_dir()
logging.basicConfig(
    filename=str(LOG_DIR / "okey.log"),
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
)
log = logging.getLogger("okey")
