from __future__ import annotations

from typing import Tuple
import math
import re

from .colour_design_system import C, color

# ═══════════════════════════════════════════════════════════════
# PASSWORD STRENGTH ENGINE
# ═══════════════════════════════════════════════════════════════


# ═══════════════════════════════════════════════════════════════

_SPECIAL_RE = re.compile(
    r"[!@#$%^&*()\-_=+\[\]{};':\"\\|,.<>/?`~]")
_SEQ_RE = re.compile(
    r"(0123|1234|2345|3456|4567|5678|6789|"
    r"abcd|bcde|cdef|defg|efgh|fghi|ghij|"
    r"hijk|ijkl|jklm|klmn|lmno|mnop|nopq|"
    r"opqr|pqrs|qrst|rstu|stuv|tuvw|uvwx|"
    r"vwxy|wxyz|zyx|yxw|xwv|wvu|vut|uts|"
    r"tsr|srq|rqp|qpo|pon|onm|nml|mlk|"
    r"lkj|kji|jih|ihg|hgf|gfe|fed|edc|"
    r"dcb|cba|987|876|765|654|543|432|321|210)"
)
_REPEAT_RE = re.compile(r"(.)\1{2,}")

# Common password list (top patterns to fast-reject)
_COMMON_PASSWORDS = frozenset({
    "password", "123456", "password1", "qwerty",
    "letmein", "monkey", "dragon", "master",
    "welcome", "admin", "root", "toor", "pass",
    "test", "abc123", "iloveyou", "sunshine",
    "princess", "shadow", "superman", "michael",
})

def _entropy_bits(password: str) -> float:
    pool = 0
    if re.search(r"[a-z]", password): pool += 26
    if re.search(r"[A-Z]", password): pool += 26
    if re.search(r"\d",    password): pool += 10
    if _SPECIAL_RE.search(password):  pool += 32
    # Extended Unicode bonus
    if any(ord(c) > 127 for c in password): pool += 64
    if pool == 0:
        return 0.0
    return len(password) * math.log2(pool)

def _crack_time(entropy: float) -> str:
    """Estimate offline crack time at 10 billion guesses/sec (modern GPU cluster)."""
    guesses = 2 ** entropy
    secs    = guesses / 10_000_000_000   # 10B/s
    if secs < 0.001:      return "< 1 millisecond"
    if secs < 1:          return f"{secs*1000:.0f} milliseconds"
    if secs < 60:         return f"{secs:.0f} seconds"
    if secs < 3_600:      return f"{secs/60:.1f} minutes"
    if secs < 86_400:     return f"{secs/3600:.1f} hours"
    if secs < 2_592_000:  return f"{secs/86400:.0f} days"
    if secs < 31_536_000: return f"{secs/2_592_000:.0f} months"
    if secs < 3_153_600_000:
        return f"{secs/31_536_000:.0f} years"
    return f"{secs/31_536_000:.2e} years"

def _strength_label(entropy: float) -> Tuple[str, str]:
    if entropy < 28:   return "VERY WEAK",   C.RED + C.BOLD
    if entropy < 36:   return "WEAK",         C.RED
    if entropy < 50:   return "MODERATE",     C.ORANGE
    if entropy < 64:   return "STRONG",       C.YELLOW
    if entropy < 80:   return "VERY STRONG",  C.GREEN
    return "EXCELLENT",   C.GREEN + C.BOLD

def _strength_bar(entropy: float) -> str:
    pct   = min(entropy / 100, 1.0)
    bar_n = int(pct * 32)
    _, col = _strength_label(entropy)
    bar   = (color("█" * bar_n, col)
             + color("░" * (32 - bar_n), C.DIM))
    return f"[{bar}]  {color(f'{entropy:.1f} bits', col)}"

def _check_rules(password: str) -> dict:
    lower = password.lower()
    return {
        "length ≥ 8":      len(password) >= 8,
        "length ≥ 12":     len(password) >= 12,
        "length ≥ 16":     len(password) >= 16,
        "lowercase":       bool(re.search(r"[a-z]", password)),
        "uppercase":       bool(re.search(r"[A-Z]", password)),
        "digit":           bool(re.search(r"\d",    password)),
        "special char":    bool(_SPECIAL_RE.search(password)),
        "no repeats (3+)": not bool(_REPEAT_RE.search(password)),
        "no sequences":    not bool(_SEQ_RE.search(lower)),
        "not common":      lower not in _COMMON_PASSWORDS,
    }

def _score_rules(rules: dict) -> int:
    weights = {
        "length ≥ 8": 5, "length ≥ 12": 10, "length ≥ 16": 15,
        "lowercase": 5, "uppercase": 5, "digit": 5,
        "special char": 10, "no repeats (3+)": 5,
        "no sequences": 5, "not common": 15,
    }
    return sum(weights.get(k, 5) for k, v in rules.items() if v)
