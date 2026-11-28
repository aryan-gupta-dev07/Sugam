from typing import Optional
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from backend.config import FRONTEND_DIR, SUPPORTED_LANGUAGES
from backend.models import ProfileData, SugamResponse
from backend.services.schemes import get_verified_schemes
from backend.services.storage import load_profile, save_profile
from backend.services.vision import analyze_document_image
from backend.services.voice import (
    handle_voice_only_query,
    synthesize_speech_base64,
    transcribe_audio,
)

app = FastAPI(
    title="Sugam API",
    description="Voice-first everyday access companion for Indian senior citizens",
    version="1.0.0",
)

app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


@app.get("/")
async def serve_home():
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/api/health")
async def health_check():
    return {"status": "ok", "languages": SUPPORTED_LANGUAGES}


@app.get("/api/profile", response_model=ProfileData)
async def get_profile():
    return load_profile()


@app.post("/api/profile", response_model=ProfileData)
async def update_profile(profile: ProfileData):
    return save_profile(profile)


@app.get("/api/schemes")
async def list_schemes(age: Optional[int] = None):
    return {"schemes": get_verified_schemes(age)}


@app.post("/api/analyze-image", response_model=SugamResponse)
async def analyze_image_endpoint(
    image: UploadFile = File(...),
    language: str = Form("Hindi"),
    question: str = Form(""),
):
    try:
        image_bytes = await image.read()
        if not image_bytes:
            raise HTTPException(status_code=400, detail="Empty image uploaded.")
        profile = load_profile()
        result = analyze_document_image(
            image_bytes=image_bytes,
            mime_type=image.content_type or "image/jpeg",
            language=language,
            user_question=question,
            profile=profile,
        )
        result.audio_base64 = await synthesize_speech_base64(
            result.spoken_reply, result.language
        )
        return result
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/api/voice-interact", response_model=SugamResponse)
async def voice_interact_endpoint(
    audio: UploadFile = File(...),
    language: str = Form("Hindi"),
    image: Optional[UploadFile] = File(None),
):
    try:
        audio_bytes = await audio.read()
        transcript = transcribe_audio(
            audio_bytes, filename=audio.filename or "speech.webm"
        )
        profile = load_profile()

        if image is not None and transcript:
            image_bytes = await image.read()
            result = analyze_document_image(
                image_bytes=image_bytes,
                mime_type=image.content_type or "image/jpeg",
                language=language,
                user_question=transcript,
                profile=profile,
            )
            result.transcript = transcript
        else:
            result = handle_voice_only_query(
                transcript=transcript,
                language=language,
                profile=profile,
            )

        result.audio_base64 = await synthesize_speech_base64(
            result.spoken_reply, result.language
        )
        return result
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))