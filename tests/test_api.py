from fastapi.testclient import TestClient

from backend.main import app
from backend.models import ProfileData
from backend.services import storage
from backend.services.voice import handle_voice_only_query

client = TestClient(app)


def test_health_endpoint():
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "ok"
    assert "Hindi" in data["languages"]
    assert "Gujarati" in data["languages"]
    assert "Tamil" in data["languages"]


def test_schemes_age_filtering():
    res_65 = client.get("/api/schemes?age=65")
    res_72 = client.get("/api/schemes?age=72")
    assert res_65.status_code == 200
    assert res_72.status_code == 200

    ids_65 = [s["id"] for s in res_65.json()["schemes"]]
    ids_72 = [s["id"] for s in res_72.json()["schemes"]]

    assert "ayushman_vaya_vandana" not in ids_65
    assert "ayushman_vaya_vandana" in ids_72
    assert "scss" in ids_65


def test_local_profile_save_read_and_merge(tmp_path, monkeypatch):
    temp_profile = tmp_path / "profile.json"
    monkeypatch.setattr(storage, "PROFILE_FILE", temp_profile)

    payload = {
        "name": "Rameshbhai Patel",
        "age": 72,
        "phone": "9876543210",
        "address": "Isanpur, Ahmedabad",
        "blood_group": "O+",
        "family_name": "Rahul",
        "family_phone": "919876500000",
        "preferred_language": "Gujarati",
    }
    post_res = client.post("/api/profile", json=payload)
    assert post_res.status_code == 200

    get_res = client.get("/api/profile")
    assert get_res.status_code == 200
    assert get_res.json()["name"] == "Rameshbhai Patel"

    merged = storage.merge_profile_updates({"blood_group": "B+"})
    assert merged.blood_group == "B+"
    assert merged.name == "Rameshbhai Patel"


def test_empty_transcript_guardrail():
    res = handle_voice_only_query(
        transcript="", language="Hindi", profile=ProfileData()
    )
    assert res.alert_level == "WARNING"
    assert res.category == "GENERAL"


def test_pii_masking_guardrail():
    raw = (
        "My OTP is 482910, Aadhaar 1234 5678 9012, "
        "Account 32145678901234, PNR 4521896320, PAN ABCDE1234F, "
        "Mobile 9876543210, WhatsApp 919876543210."
    )
    masked = storage.mask_sensitive_text(raw)

    assert "482910" not in masked
    assert "1234 5678" not in masked
    assert "3214567890" not in masked
    assert "4521896320" not in masked
    assert "ABCDE1234F" not in masked
    # Mobile & WhatsApp numbers remain intact for Voice Vault
    assert "9876543210" in masked
    assert "919876543210" in masked


def test_local_history_rolling_window_and_masking(tmp_path, monkeypatch):
    temp_history = tmp_path / "history.json"
    monkeypatch.setattr(storage, "HISTORY_FILE", temp_history)

    for i in range(10):
        storage.append_history(
            category="BILL_NEWSPAPER",
            summary=f"Bill #{i} with OTP is 998877",
            key_points=[f"Amount Rs {1000 + i}"],
        )

    recent = storage.load_recent_history()
    assert len(recent) == storage.MAX_HISTORY_ITEMS
    assert "Bill #9" in recent[-1]["summary"]
    assert "998877" not in recent[-1]["summary"]