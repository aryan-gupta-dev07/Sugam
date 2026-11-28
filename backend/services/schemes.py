import json
from typing import List, Optional
from backend.config import SCHEMES_FILE


def get_verified_schemes(age: Optional[int] = None) -> List[dict]:
    if not SCHEMES_FILE.exists():
        return []
    schemes = json.loads(SCHEMES_FILE.read_text(encoding="utf-8"))
    if age is None:
        return schemes
    return [s for s in schemes if age >= s.get("min_age", 60)]