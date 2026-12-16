from __future__ import annotations

import secrets
import string

# ═══════════════════════════════════════════════════════════════
# PASSWORD GENERATOR
# ═══════════════════════════════════════════════════════════════


# ═══════════════════════════════════════════════════════════════

def generate_password(
    length: int = 20,
    use_lower: bool = True,
    use_upper: bool = True,
    use_digits: bool = True,
    use_special: bool = True,
    exclude_ambiguous: bool = False,
    custom_special: str = "",
) -> str:
    """
    Generate a cryptographically secure random password.

    Guarantees at least one character from each enabled class
    and uses secrets.choice for uniform random selection.
    """
    if length < 4:
        raise ValueError("Password length must be ≥ 4.")

    alphabet = ""
    required = []

    lower_chars   = string.ascii_lowercase
    upper_chars   = string.ascii_uppercase
    digit_chars   = string.digits
    special_chars = (custom_special
                     if custom_special
                     else r"!@#$%^&*()-_=+[]{}|;:,.<>?")

    if exclude_ambiguous:
        ambiguous = set("0O1lI|`")
        lower_chars   = "".join(c for c in lower_chars   if c not in ambiguous)
        upper_chars   = "".join(c for c in upper_chars   if c not in ambiguous)
        digit_chars   = "".join(c for c in digit_chars   if c not in ambiguous)
        special_chars = "".join(c for c in special_chars if c not in ambiguous)

    if use_lower   and lower_chars:
        alphabet += lower_chars
        required.append(secrets.choice(lower_chars))
    if use_upper   and upper_chars:
        alphabet += upper_chars
        required.append(secrets.choice(upper_chars))
    if use_digits  and digit_chars:
        alphabet += digit_chars
        required.append(secrets.choice(digit_chars))
    if use_special and special_chars:
        alphabet += special_chars
        required.append(secrets.choice(special_chars))

    if not alphabet:
        raise ValueError("At least one character class must be enabled.")

    remaining = [secrets.choice(alphabet)
                 for _ in range(length - len(required))]
    pool = required + remaining

    # Shuffle using Fisher-Yates with secrets
    for i in range(len(pool) - 1, 0, -1):
        j = secrets.randbelow(i + 1)
        pool[i], pool[j] = pool[j], pool[i]

    return "".join(pool)
