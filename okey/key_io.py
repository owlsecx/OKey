from __future__ import annotations

from pathlib import Path
import json

from .config import OUTPUT_DIR, TOOL

# ═══════════════════════════════════════════════════════════════
# KEY EXPORT / IMPORT (portable JSON)
# ═══════════════════════════════════════════════════════════════


# ═══════════════════════════════════════════════════════════════

def export_key(path: Path, data: dict) -> None:
    """Write key bundle to JSON file."""
    OUTPUT_DIR.mkdir(exist_ok=True)
    path.write_text(
        json.dumps(data, indent=2),
        encoding="utf-8",
    )

def import_key(path: Path) -> dict:
    """Read and validate a key bundle JSON file."""
    raw = path.read_text(encoding="utf-8")
    data = json.loads(raw)
    required = {"tool", "ts", "params", "salt_hex"}
    missing  = required - set(data.keys())
    if missing:
        raise ValueError(
            f"Key bundle missing fields: {missing}")
    if data.get("tool") != TOOL:
        raise ValueError(
            "File was not created by OKey.")
    return data
