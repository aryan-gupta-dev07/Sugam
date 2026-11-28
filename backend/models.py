from typing import List, Optional
from pydantic import BaseModel, Field


class ProfileData(BaseModel):
    name: str = ""
    age: Optional[int] = None
    phone: str = ""
    address: str = ""
    blood_group: str = ""
    family_name: str = ""
    family_phone: str = ""
    preferred_language: str = "Hindi"


class SugamResponse(BaseModel):
    category: str = Field(
        default="GENERAL",
        description="BANK_FORM | MEDICINE_HEALTH | BILL_NEWSPAPER | SCAM_SHIELD | GOVT_SCHEME | PROFILE_VAULT | GENERAL",
    )
    language: str = "Hindi"
    alert_level: str = Field(
        default="INFO",
        description="INFO | SAFE | DANGER | WARNING",
    )
    alert_banner: str = ""
    spoken_reply: str
    bullets: List[str] = Field(default_factory=list)
    formal_english: str = ""
    disclaimer: str = ""
    transcript: str = ""
    audio_base64: str = ""
    profile_updated: bool = False