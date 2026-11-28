import json
import re
from datetime import date
from typing import List, Optional
from backend.config import HISTORY_FILE, MAX_HISTORY_ITEMS, PROFILE_FILE
from backend.models import ProfileData


def _mask_long_digits(match: re.Match) -> str:
    num = match.group(0)
    # Preserve 12-digit Indian WhatsApp numbers (91 + 10-digit mobile) for Voice Vault
    if len(num) == 12 and num.startswith("91") and num[2] in "6789":
        return num
    return "X" * (len(num) - 4) + num[-4:]


def mask_sensitive_text(text: str) -> str:
    """Scrubs OTP, PIN, CVV, PAN, PNR, Aadhaar, and long bank/card numbers."""
    if not text:
        return ""

    # 1. OTP / PIN / CVV / MPIN (both 'OTP is 123456' and '123456 is my OTP')
    masked = re.sub(
        r"(?i)\b(otp|cvv|m?pin|password)(\s*(?:is|hai|:|-)?\s*)(\d{3,8})\b",
        r"\1\2XXXX",
        text,
    )
    masked = re.sub(
        r"(?i)\b(\d{4,8})(\s+(?:is|hai|mera|my)?\s*(?:otp|cvv|m?pin))\b",
        r"XXXX\2",
        masked,
    )

    # 2. IRCTC 10-digit PNR
    masked = re.sub(
        r"(?i)\b(pnr)(\s*(?:no\.?|number|is|:|-)?\s*)(\d{10})\b",
        r"\1\2XXXXXX",
        masked,
    )

    # 3. Indian PAN Card (e.g., ABCDE1234F)
    masked = re.sub(r"\b[A-Z]{5}\d{4}[A-Z]\b", "XXXXX****X", masked)

    # 4. Formatted Aadhaar (12 digits) or Card (16 digits) with spaces/hyphens
    masked = re.sub(
        r"\b\d{4}[\s-]\d{4}[\s-]\d{4}(?:[\s-]\d{4})?\b",
        lambda m: "XXXX-XXXX-" + re.sub(r"\D", "", m.group(0))[-4:],
        masked,
    )

    # 5. Raw 11-19 digit Bank Account / Card / unformatted Aadhaar numbers
    masked = re.sub(r"\b\d{11,19}\b", _mask_long_digits, masked)

    return masked


def load_profile() -> ProfileData:
    if not PROFILE_FILE.exists():
        return ProfileData()
    try:
        raw = json.loads(PROFILE_FILE.read_text(encoding="utf-8"))
        return ProfileData(**raw)
    except Exception:
        return ProfileData()


def save_profile(profile: ProfileData) -> ProfileData:
    PROFILE_FILE.parent.mkdir(parents=True, exist_ok=True)
    PROFILE_FILE.write_text(
        json.dumps(profile.model_dump(), indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return profile


def merge_profile_updates(updates: dict) -> ProfileData:
    current = load_profile().model_dump()
    for key, val in updates.items():
        if key in current and val not in (None, "", "null"):
            if key == "age":
                try:
                    current[key] = int(val)
                except (TypeError, ValueError):
                    continue
            else:
                current[key] = str(val).strip()
    return save_profile(ProfileData(**current))


def load_recent_history(limit: int = MAX_HISTORY_ITEMS) -> List[dict]:
    if not HISTORY_FILE.exists():
        return []
    try:
        items = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
        if not isinstance(items, list):
            return []
        return items[-limit:]
    except Exception:
        return []


def append_history(
    category: str,
    summary: str,
    key_points: Optional[List[str]] = None,
) -> List[dict]:
    history = load_recent_history(limit=MAX_HISTORY_ITEMS)
    safe_summary = mask_sensitive_text(summary).strip()[:280]
    safe_points = [
        mask_sensitive_text(str(p)).strip()[:140]
        for p in (key_points or [])[:3]
        if str(p).strip()
    ]

    history.append(
        {
            "date": date.today().isoformat(),
            "category": category,
            "summary": safe_summary,
            "points": safe_points,
        }
    )

    trimmed = history[-MAX_HISTORY_ITEMS:]
    HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    HISTORY_FILE.write_text(
        json.dumps(trimmed, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return trimmed


def clear_history() -> None:
    if HISTORY_FILE.exists():
        HISTORY_FILE.unlink()