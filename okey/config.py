from __future__ import annotations

from .logging_setup import _okey_state_dir

# ═══════════════════════════════════════════════════════════════
# IDENTITY & PATHS
# ═══════════════════════════════════════════════════════════════


TOOL       = "OKey"
VERSION    = "2.0.0"
DEV        = "khaled.s.haddad"
SITE       = "owlsec.org"
YEAR       = "2026"
OUTPUT_DIR = _okey_state_dir() / "output"
