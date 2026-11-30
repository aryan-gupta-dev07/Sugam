import base64
import json
from datetime import date
from io import BytesIO

from google import genai
from google.genai import types
from groq import Groq

from backend.config import GEMINI_API_KEY, GEMINI_FALLBACK_MODELS, GROQ_API_KEY
from backend.models import ProfileData, SugamResponse
from backend.services.storage import (
    append_history,
    load_recent_history,
    mask_sensitive_text,
)

STABLE_GEMINI_MODELS = [
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-2.0-flash",
]

PREFERRED_GROQ_VISION_MODELS = [
    "meta-llama/llama-4-scout-17b-16e-instruct",
]


def _get_gemini_client() -> genai.Client:
    if not GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY missing hai. Kripya .env file check karein.")
    if GEMINI_API_KEY.startswith("AQ."):
        return genai.Client(vertexai=True, api_key=GEMINI_API_KEY)
    return genai.Client(api_key=GEMINI_API_KEY)


def _compress_image_if_needed(image_bytes: bytes, mime_type: str) -> tuple[bytes, str]:
    safe_mime = mime_type or "image/jpeg"
    if len(image_bytes) <= 2_500_000:
        return image_bytes, safe_mime
    try:
        from PIL import Image

        img = Image.open(BytesIO(image_bytes))
        if img.mode not in ("RGB", "L"):
            img = img.convert("RGB")
        img.thumbnail((1280, 1280))
        buf = BytesIO()
        img.save(buf, format="JPEG", quality=82)
        return buf.getvalue(), "image/jpeg"
    except Exception:
        return image_bytes, safe_mime


def _get_groq_vision_models(groq_client: Groq) -> list[str]:
    try:
        available = [
            m.id for m in groq_client.models.list().data if getattr(m, "id", None)
        ]
    except Exception:
        return list(PREFERRED_GROQ_VISION_MODELS)

    vision_keywords = ("llama-4", "vision", "-vl", "vl-", "pixtral", "llava")
    detected = [
        mid for mid in available if any(k in mid.lower() for k in vision_keywords)
    ]
    ordered = [m for m in PREFERRED_GROQ_VISION_MODELS if m in available]
    for mid in detected:
        if mid not in ordered:
            ordered.append(mid)
    return ordered


def _clean_json(text: str) -> dict:
    cleaned = (text or "").strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[1]
        if cleaned.endswith("```"):
            cleaned = cleaned.rsplit("```", 1)[0]
    cleaned = cleaned.strip()
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end != -1:
        cleaned = cleaned[start : end + 1]
    return json.loads(cleaned)


def _generate_vision_json(image_bytes: bytes, mime_type: str, system_prompt: str) -> str:
    gemini_err = None
    groq_err = None
    image_bytes, safe_mime = _compress_image_if_needed(image_bytes, mime_type)

    if GEMINI_API_KEY:
        try:
            gemini_client = _get_gemini_client()
            models_to_try = list(
                dict.fromkeys([*STABLE_GEMINI_MODELS, *GEMINI_FALLBACK_MODELS])
            )
            for model_name in models_to_try:
                try:
                    response = gemini_client.models.generate_content(
                        model=model_name,
                        contents=[
                            types.Part.from_bytes(
                                data=image_bytes,
                                mime_type=safe_mime,
                            ),
                            system_prompt,
                        ],
                        config=types.GenerateContentConfig(
                            response_mime_type="application/json",
                            temperature=0.2,
                        ),
                    )
                    if response.text and response.text.strip():
                        return response.text
                except Exception as exc:
                    err_msg = str(exc)
                    gemini_err = f"Gemini({model_name}): {err_msg[:220]}"
                    if any(
                        code in err_msg
                        for code in (
                            "401",
                            "403",
                            "UNAUTHENTICATED",
                            "PERMISSION_DENIED",
                        )
                    ):
                        break
                    continue
        except Exception as exc:
            gemini_err = f"Gemini(init): {str(exc)[:220]}"

    if GROQ_API_KEY:
        try:
            b64_image = base64.b64encode(image_bytes).decode("utf-8")
            groq_client = Groq(api_key=GROQ_API_KEY)
            groq_models = _get_groq_vision_models(groq_client)
            if not groq_models:
                groq_err = "Groq: account par koi active vision model nahi mila"
            for model_name in groq_models:
                try:
                    completion = groq_client.chat.completions.create(
                        model=model_name,
                        messages=[
                            {
                                "role": "user",
                                "content": [
                                    {"type": "text", "text": system_prompt},
                                    {
                                        "type": "image_url",
                                        "image_url": {
                                            "url": f"data:{safe_mime};base64,{b64_image}",
                                        },
                                    },
                                ],
                            }
                        ],
                        temperature=0.2,
                    )
                    content = completion.choices[0].message.content or ""
                    if content.strip():
                        return content
                except Exception as exc:
                    groq_err = f"Groq({model_name}): {str(exc)[:220]}"
                    continue
        except Exception as exc:
            groq_err = f"Groq(init): {str(exc)[:220]}"

    parts = [p for p in (gemini_err, groq_err) if p]
    raise RuntimeError(" | ".join(parts) if parts else "Vision AI service abhi busy hai.")


def analyze_document_image(
    image_bytes: bytes,
    mime_type: str,
    language: str,
    user_question: str,
    profile: ProfileData,
) -> SugamResponse:
    today_str = date.today().isoformat()
    profile_ctx = json.dumps(profile.model_dump(), ensure_ascii=False)
    history_ctx = json.dumps(load_recent_history(), ensure_ascii=False)
    safe_question = mask_sensitive_text(user_question or "")

    system_prompt = f"""
You are Sugam, a warm, calm, respectful AI voice companion for Indian senior citizens.
Today's date is {today_str}.
Target response language: {language}.
Write natural, everyday spoken {language} (no textbook or overly formal words).
If the user explicitly asks in their question to explain in another Indian language (Hindi, Gujarati, Marathi, Tamil, Telugu, Bengali, Kannada, Malayalam, Punjabi, Odia, Assamese, or English), switch immediately and set the "language" field to that language name in English.

Locally saved senior profile (use ONLY to guide filling bank/govt forms):
{profile_ctx}

Recent masked conversation & scan history (for continuity if the user refers to an earlier bill, medicine, or ticket):
{history_ctx}

User's spoken question (if any): "{safe_question or 'Explain this image clearly in simple words.'}"

STRICT SAFETY, PRIVACY & ROUTING RULES:
1. PRIVACY OUTPUT MASKING (CRITICAL):
   NEVER repeat full bank account numbers, Aadhaar numbers, PAN numbers, debit/credit card numbers, CVV, PIN, live OTPs, or full 10-digit PNRs in your response. If referencing them, show ONLY the last 4 digits (e.g., "XX1234"). If the user scanned an ATM card, CVV, or live OTP screen, set alert_level="WARNING" and remind them politely never to share OTP/PIN/card photos.

2. BLURRY / DARK / UNREADABLE IMAGE CHECK:
   If key text (especially medicine dosage/expiry or bill/bank amounts) is unreadable, blurry, or too dark, DO NOT GUESS.
   Set category="GENERAL", alert_level="WARNING", alert_banner="PHOTO SAAF NAHI HAI / RETAKE PHOTO", and politely ask in {language} to retake the photo in bright light holding the phone steady.

3. AUTO-CLASSIFY into ONE category:
- BANK_FORM: Explain what the form is for, list required documents, and give a clear numbered BOX-BY-BOX filling guide (e.g., "Box 1: Write your full name in capital letters"). Use saved profile details where helpful. Provide clean formal English text in "formal_english" ready to copy.
  - BANK_SMS: For legitimate bank SMS alerts or passbook entries, decode confusing banking terms (AMB Penalty, ECS/NACH Debit, UPI AutoPay, Lien, IMPS Cr/Dr). Clearly state if money was CREDITED or DEBITED, the exact amount, why it happened, and one simple next step. Set alert_level="INFO" (or "DANGER" if it looks like unauthorized fraud).
  - TRAVEL_TICKET: For IRCTC train tickets, SMS booking alerts, or boarding passes, clearly explain status (Confirmed / RAC / Waitlist), Coach & Seat/Berth type (e.g., Side Lower / Lower Berth), Departure date & time, and boarding station in 3 simple points.
  - MEDICINE_HEALTH: ALWAYS check the expiry date first against today's date ({today_str}). If EXPIRED, set alert_level="DANGER" and alert_banner="EXPIRED MEDICINE - DO NOT TAKE". Otherwise set alert_level="INFO". Simply explain common use and dosage timing (before/after food) if visible. For home BP/sugar monitor readings, state simply whether it appears normal or elevated without diagnosing. Always add a doctor-consultation caution in "disclaimer". Never prescribe medicines.
  - BILL_NEWSPAPER: Summarize into EXACTLY 3 short, easy spoken bullets (for electricity/utility bills: Units consumed, Total amount, Due date; for newspapers: 3 main takeaways).
  - SCAM_SHIELD: For suspicious SMS/WhatsApp screenshots, inspect carefully for fake KYC, bank account freeze threats, digital arrest, lottery, fake electricity disconnection, or shortened phishing links. Set alert_level="DANGER" (alert_banner="SCAM ALERT - DO NOT CLICK OR SHARE OTP") or alert_level="SAFE" (alert_banner="LOOKS SAFE"). Explain clearly why.
  - GENERAL: Any other everyday document, grocery nutrition label, or object.

Return ONLY valid JSON with these exact keys (no extra text outside JSON):
{{
  "category": "BANK_FORM | BANK_SMS | TRAVEL_TICKET | MEDICINE_HEALTH | BILL_NEWSPAPER | SCAM_SHIELD | GENERAL",
  "language": "{language}",
  "alert_level": "INFO | SAFE | DANGER | WARNING",
  "alert_banner": "Short bold heading if alert needed, else empty string",
  "spoken_reply": "Warm, calm, slow-paced 2-4 sentence spoken explanation in the target language",
  "bullets": ["Short point 1", "Short point 2", "Short point 3"],
  "formal_english": "Clean formal English text for forms or doctor/family, else empty string",
  "disclaimer": "Mandatory medical or financial caution if applicable, else empty string"
}}
"""

    raw_text = _generate_vision_json(image_bytes, mime_type, system_prompt)
    data = _clean_json(raw_text)
    data["spoken_reply"] = mask_sensitive_text(data.get("spoken_reply", ""))
    data["bullets"] = [mask_sensitive_text(str(b)) for b in data.get("bullets", [])]
    data["formal_english"] = mask_sensitive_text(data.get("formal_english", ""))

    result = SugamResponse(**data)

    if result.alert_level != "WARNING" and result.spoken_reply:
        append_history(
            category=result.category,
            summary=result.spoken_reply,
            key_points=result.bullets,
        )

    return result