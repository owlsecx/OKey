from __future__ import annotations

# ═══════════════════════════════════════════════════════════════
#  OPTIONAL DEPENDENCIES
# ═══════════════════════════════════════════════════════════════
# bcrypt / argon2-cffi enable those KDFs; pyperclip enables clipboard.
# All optional: callers guard on HAVE_*, and names fall back so that
# importing them is always safe.

try:
    import bcrypt as _bcrypt
    HAVE_BCRYPT = True
except ImportError:
    _bcrypt = None
    HAVE_BCRYPT = False

try:
    from argon2 import PasswordHasher as _A2PH
    from argon2.exceptions import VerifyMismatchError, VerifyMismatchError as _VME
    HAVE_ARGON2 = True
except ImportError:
    HAVE_ARGON2 = False
    _A2PH = None

    class _VME(Exception):
        pass

    VerifyMismatchError = _VME

try:
    import pyperclip
    HAVE_CLIP = True
except ImportError:
    pyperclip = None
    HAVE_CLIP = False
