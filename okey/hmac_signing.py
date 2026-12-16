from __future__ import annotations

import hmac as _hmac

# ═══════════════════════════════════════════════════════════════
# HMAC SIGNING
# ═══════════════════════════════════════════════════════════════


# ═══════════════════════════════════════════════════════════════

def hmac_sign(key: bytes, message: bytes,
              algo: str = "sha256") -> bytes:
    """Compute HMAC-<algo> of message with key."""
    return _hmac.new(key, message, algo).digest()

def hmac_verify(key: bytes, message: bytes,
                tag: bytes, algo: str = "sha256") -> bool:
    """Constant-time HMAC verification."""
    expected = _hmac.new(key, message, algo).digest()
    return _hmac.compare_digest(expected, tag)
