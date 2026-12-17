import re

PHONE_RE = re.compile(r"0[5-7]\d{8}")


def normalize_phone(value):
    """'+212 6 12-34-56-78' -> '0612345678'. Renvoie '' si ce n'est pas un numéro marocain."""
    digits = re.sub(r"\D", "", value or "")
    if digits.startswith("00212"):
        digits = digits[5:]
    elif digits.startswith("212"):
        digits = digits[3:]
    if len(digits) == 9 and digits[0] in "567":
        digits = "0" + digits
    return digits if PHONE_RE.fullmatch(digits) else ""
