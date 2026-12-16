from __future__ import annotations

import hashlib
import hmac as _hmac

from .colour_design_system import _warn
from .optional_deps import HAVE_ARGON2, HAVE_BCRYPT, _A2PH, _VME, _bcrypt

# ═══════════════════════════════════════════════════════════════
# KDF IMPLEMENTATIONS
# ═══════════════════════════════════════════════════════════════


# ═══════════════════════════════════════════════════════════════

def kdf_pbkdf2(password: str,
               salt: bytes,
               iterations: int = 600_000,
               dk_len: int = 32,
               algo: str = "sha256") -> bytes:
    """PBKDF2 — NIST SP 800-132 recommended standard."""
    if iterations < 1:
        raise ValueError("Iterations must be ≥ 1.")
    if dk_len < 1:
        raise ValueError("Output length must be ≥ 1 byte.")
    return hashlib.pbkdf2_hmac(
        algo,
        password.encode("utf-8"),
        salt,
        iterations,
        dklen=dk_len,
    )

def kdf_scrypt(password: str,
               salt: bytes,
               n: int = 2**14,
               r: int = 8,
               p: int = 1,
               dk_len: int = 32) -> bytes:
    """scrypt — memory-hard KDF (Colin Percival, 2009)."""
    if n < 2 or (n & (n - 1)) != 0:
        raise ValueError("scrypt N must be a power of 2 ≥ 2.")
    return hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt, n=n, r=r, p=p,
        dklen=dk_len,
    )

def kdf_bcrypt_hash(password: str, rounds: int = 12) -> bytes:
    """bcrypt — adaptive password hash (OpenBSD)."""
    if not HAVE_BCRYPT:
        raise ImportError("pip install bcrypt")
    pw = password.encode("utf-8")
    if len(pw) > 72:
        _warn("bcrypt truncates passwords > 72 bytes.")
    return _bcrypt.hashpw(pw, _bcrypt.gensalt(rounds=rounds))

def kdf_bcrypt_verify(password: str, hashed: bytes) -> bool:
    if not HAVE_BCRYPT:
        raise ImportError("pip install bcrypt")
    return _bcrypt.checkpw(
        password.encode("utf-8"), hashed)

def kdf_argon2_hash(password: str,
                    time_cost: int = 3,
                    memory_cost: int = 65536,
                    parallelism: int = 4) -> str:
    """Argon2id — winner of the Password Hashing Competition 2015."""
    if not HAVE_ARGON2:
        raise ImportError("pip install argon2-cffi")
    ph = _A2PH(
        time_cost=time_cost,
        memory_cost=memory_cost,
        parallelism=parallelism,
    )
    return ph.hash(password)

def kdf_argon2_verify(password: str, hashed: str) -> bool:
    if not HAVE_ARGON2:
        raise ImportError("pip install argon2-cffi")
    ph = _A2PH()
    try:
        return ph.verify(hashed, password)
    except _VME:
        return False
    except Exception:
        return False



def kdf_hkdf(ikm: bytes,
             salt: bytes,
             info: bytes = b"",
             length: int = 32,
             algo: str = "sha256") -> bytes:
    """HKDF (RFC 5869) extract-then-expand. NEW v1.1.

    Prefer for deriving keys from high-entropy IKM / ECDH secrets.
    Not a password hash — use Argon2/scrypt for passwords.
    """
    digest_size = hashlib.new(algo).digest_size
    if length < 1 or length > 255 * digest_size:
        raise ValueError("HKDF length out of range for hash")
    if not salt:
        salt = b"\x00" * digest_size
    prk = _hmac.new(salt, ikm, algo).digest()
    okm = b""
    prev = b""
    counter = 1
    while len(okm) < length:
        prev = _hmac.new(prk, prev + info + bytes([counter]), algo).digest()
        okm += prev
        counter += 1
    return okm[:length]
