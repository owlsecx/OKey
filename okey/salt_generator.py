from __future__ import annotations

import secrets

# ═══════════════════════════════════════════════════════════════
# SALT GENERATOR
# ═══════════════════════════════════════════════════════════════


# ═══════════════════════════════════════════════════════════════

def gen_salt(n_bytes: int = 32) -> bytes:
    """Generate a cryptographically secure random salt."""
    if n_bytes < 1 or n_bytes > 4096:
        raise ValueError("Salt size must be 1–4096 bytes.")
    return secrets.token_bytes(n_bytes)
