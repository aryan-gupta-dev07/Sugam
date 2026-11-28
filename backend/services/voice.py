import asyncio
import base64
import io
import json

import edge_tts
from google import genai
from google.genai import types
from groq import Groq

from backend.config import (
    GEMINI_API_KEY,
    GEMINI_FALLBACK_MODELS,
    GROQ_API_KEY,
    GROQ_TEXT_MODELS,
    TTS_VOICES,
)
from backend.models import ProfileData, SugamResponse
from backend.services.schemes import get_verified_schemes
from backend.services.storage import (
    append_history,
    load_recent_history,
    mask_sensitive_text,
    merge_profile_updates,
)


def _get_groq_client() -> Groq:
    if not GROQ_API_KEY:
        raise RuntimeError("GROQ_API_KEY missing hai. Kripya .env file check karein.")
    return Groq(api_key=GROQ_API_KEY)


def _get_gemini_client() -> genai.Client:
    if not GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY missing hai. Kripya .env file check karein.")
    return genai.Client(api_key=GEMINI_API_KEY)


def _extract_json(text: str) -> dict:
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


def transcribe_audio(audio_bytes: bytes, filename: str = "speech.webm") -> str:
    if len(audio_bytes) < 800:
        return ""
    client = _get_groq_client()
    result = client.audio.transcriptions.create(
        file=(filename, audio_bytes),
        model="whisper-large-v3-turbo",
        response_format="json",
        temperature=0.0,
    )
    return (result.text or "").strip()


async def synthesize_speech_base64(text: str, language: str = "Hindi") -> str:
    if not text or not text.strip():
        return ""
    voice = TTS_VOICES.get(language)
    if not voice:
        return ""

    async def _generate() -> str:
        communicate = edge_tts.Communicate(text=text, voice=voice, rate="-8%")
        audio_buffer = io.BytesIO()
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_buffer.write(chunk["data"])
        return base64.b64encode(audio_buffer.getvalue()).decode("utf-8")

    try:
        return await asyncio.wait_for(_generate(), timeout=8.0)
    except Exception:
        return ""


def _generate_voice_json(prompt: str) -> str:
    last_error = None

    # 1. Primary: Active Groq models (fast 1-2 sec response)
    if GROQ_API_KEY:
        groq_client = _get_groq_client()
        for model_name in GROQ_TEXT_MODELS:
            try:
                completion = groq_client.chat.completions.create(
                    model=model_name,
                    messages=[{"role": "user", "content": prompt}],
                    response_format={"type": "json_object"},
                    temperature=0.2,
                )
                return completion.choices[0].message.content or ""
            except Exception as exc:
                last_error = exc
                continue

    # 2. Backup Fallback: Gemini Flash models
    if GEMINI_API_KEY:
        gemini_client = _get_gemini_client()
        for model_name in GEMINI_FALLBACK_MODELS:
            try:
                response = gemini_client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        temperature=0.2,
                    ),
                )
                return response.text or ""
            except Exception as exc:
                last_error = exc
                err_msg = str(exc)
                if any(code in err_msg for code in ("503", "429", "404", "UNAVAILABLE")):
                    continue
                raise

    raise RuntimeError(f"AI service abhi busy hai: {last_error}")


def handle_voice_only_query(
    transcript: str,
    language: str,
    profile: ProfileData,
) -> SugamResponse:
    if not transcript or len(transcript.strip()) < 2:
        return SugamResponse(
            category="GENERAL",
            language=language,
            alert_level="WARNING",
            alert_banner="Awaaz Saaf Nahi Aayi",
            spoken_reply="Maaf kijiye, awaaz saaf nahi aayi. Kripya phone ke thoda paas bolkar dobara kahiye.",
            bullets=["Phone ke thoda paas aakar dobara Bolo button dabayein."],
            transcript="",
        )

    safe_transcript = mask_sensitive_text(transcript)
    verified_schemes = get_verified_schemes(profile.age)
    recent_history = load_recent_history()

    prompt = f"""
You are Sugam, a warm, patient voice-first companion for Indian senior citizens.
User spoke: "{safe_transcript}"
Active language: {language}.
If the user explicitly asks to speak in another Indian language (Hindi, Gujarati, Marathi, Tamil, Telugu, Bengali, Kannada, Malayalam, Punjabi, Odia, Assamese, or English), switch immediately and set "language" to that language name in English.

Locally saved senior profile:
{json.dumps(profile.model_dump(), ensure_ascii=False)}

Recent past conversations & scanned documents (USE THIS whenever the user asks about a previous bill, medicine, ticket, bank SMS, or earlier conversation):
{json.dumps(recent_history, ensure_ascii=False)}

Verified Indian Senior Citizen Government Schemes (USE ONLY THIS DATA for scheme answers — NEVER invent amounts, ages, or scheme names):
{json.dumps(verified_schemes, ensure_ascii=False)}

PRIVACY RULE:
Never repeat full Aadhaar, PAN, OTP, PIN, PNR, or full bank account numbers. Mask them if needed.

Determine the user's intent and pick ONE category:
1. FORMAL_LETTER: User wants to draft a formal English application or complaint letter (e.g., to a Bank Manager to block a lost ATM card / reissue passbook, electricity board complaint, housing society request, or hospital/pension letter). Put the complete, polite, ready-to-copy English letter in "formal_english" using their saved name, phone, and address where available (use clean placeholders like "[Account Number]" or "[Date]" for missing/sensitive details). In "spoken_reply", calmly explain in {language} what the letter says.
2. PROFILE_VAULT: User wants to save OR hear their personal/family details (name, age, phone, address, blood_group, family_name, family_phone). If saving new info, extract exact fields into "profile_updates" and read the saved details back slowly for confirmation.
3. GOVT_SCHEME: User asks about senior citizen government schemes, pension, Ayushman card, health cover, savings scheme, or concessions. Answer strictly from the verified schemes JSON above in 3 crisp points (Benefit, Required Documents, Where to Apply).
4. MEDICINE_HEALTH: User describes physical symptoms for a doctor visit or asks about an earlier scanned medicine. Give calm, supportive guidance, ALWAYS include a doctor-consultation disclaimer, and generate a clean, formal English doctor summary in "formal_english".
5. SCAM_SHIELD: User describes a suspicious phone call, KYC message, OTP request, or digital arrest threat. Give clear DANGER or SAFE alert_level and warn never to share OTP or click unknown links.
6. GENERAL: Follow-up questions about past scanned bills/tickets/documents (from recent history above) or any other everyday help.

Return ONLY valid JSON:
{{
  "category": "FORMAL_LETTER | PROFILE_VAULT | GOVT_SCHEME | MEDICINE_HEALTH | SCAM_SHIELD | GENERAL",
  "language": "{language}",
  "alert_level": "INFO | SAFE | DANGER | WARNING",
  "alert_banner": "",
  "spoken_reply": "Warm, simple, slow-paced 2-4 sentence response in the target language",
  "bullets": ["Point 1", "Point 2", "Point 3"],
  "formal_english": "Complete formal English letter or doctor/form summary if relevant, else empty string",
  "disclaimer": "Medical or financial safety note if applicable, else empty string",
  "profile_updates": {{}}
}}
"""

    raw = _generate_voice_json(prompt)
    data = _extract_json(raw)

    profile_updates = data.pop("profile_updates", None) or {}
    updated = False
    if profile_updates and any(
        v not in (None, "", "null") for v in profile_updates.values()
    ):
        merge_profile_updates(profile_updates)
        updated = True

    data["spoken_reply"] = mask_sensitive_text(data.get("spoken_reply", ""))
    data["bullets"] = [mask_sensitive_text(str(b)) for b in data.get("bullets", [])]
    data["formal_english"] = mask_sensitive_text(data.get("formal_english", ""))

    result = SugamResponse(**data, transcript=safe_transcript, profile_updated=updated)

    if result.alert_level != "WARNING" and result.spoken_reply:
        append_history(
            category=result.category,
            summary=result.spoken_reply,
            key_points=result.bullets,
        )

    return result