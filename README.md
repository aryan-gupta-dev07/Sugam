# Sugam (सुगम) — Voice & Photo AI Companion for Indian Senior Citizens

> **Two buttons. Zero typing. Calm, private, regional-language clarity for everyday life.**

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-Whisper%20%2B%20Fast%20LLM-orange)
![Gemini](https://img.shields.io/badge/Google%20GenAI-Vision%20%26%20Fallback-4285F4?logo=google&logoColor=white)
![Languages](https://img.shields.io/badge/Indian%20Languages-12%20Supported-brightgreen)
![Tests](https://img.shields.io/badge/Pytest-6%2F6%20Passing-success)

**Sugam** is an accessible, voice-first and vision-enabled AI companion designed specifically for Indian senior citizens. Instead of forcing elders to navigate tiny keyboards, confusing English paperwork, or complex multi-screen apps, Sugam reduces everyday digital and document tasks to **two large, high-contrast buttons**:

1. **Photo Lo (Scan)** — Point at any bank form, blood test report, medicine strip, IRCTC train ticket, electricity bill, newspaper article, or suspicious WhatsApp/SMS screenshot.
2. **Bolo (Speak)** — Ask follow-up questions, save personal details to a local voice vault, check verified government schemes, verify scam calls, or draft formal English letters—completely hands-free in their own language.

---

## Table of Contents

1. [The Problem We Are Solving](#the-problem-we-are-solving)
2. [Built with Wispr Flow](#built-with-wispr-flow)
3. [Key Capabilities & Smart Routing](#key-capabilities--smart-routing)
4. [System Architecture & Multi-Model Resilience](#system-architecture--multi-model-resilience)
5. [Privacy, Safety & Senior-First Guardrails](#privacy-safety--senior-first-guardrails)
6. [Supported Indian Languages & Neural Voices](#supported-indian-languages--neural-voices)
7. [Project Structure](#project-structure)
8. [Technology Stack](#technology-stack)
9. [Local Setup & Running the App](#local-setup--running-the-app)
10. [Running Automated Tests](#running-automated-tests)
11. [End-to-End Demo Walkthrough](#end-to-end-demo-walkthrough)
12. [Future Roadmap](#future-roadmap)

---

## The Problem We Are Solving

Over 140 million senior citizens in India live in an increasingly digital-first ecosystem where everyday essentials—banking, healthcare, rail travel, utility billing, and government welfare—rely heavily on English text, dense jargon, and mobile apps.

Common daily hurdles elders face:
- **Document & Jargon Overload:** Decoding medical lab reports (HbA1c, Fasting Sugar, Cholesterol), bank SMS alerts (`AMB Penalty`, `ECS/NACH Debit`, `UPI AutoPay`), and English bank/KYC forms.
- **Medication Risks:** Struggling to read tiny print on medicine strips—especially expiry dates and dosage timing.
- **Rising Digital Scams:** Falling prey to fake KYC freeze threats, "digital arrest" calls, electricity disconnection scams, and phishing links.
- **Dependence on Family:** Waiting for children or relatives to draft a simple English bank application, explain a train ticket's coach/berth, or look up senior citizen schemes.
- **Typing Fatigue:** Small mobile keyboards, complex menus, and English-only interfaces create immediate friction.

**Sugam solves this with dignity and independence:** seniors just take a photo or press **Bolo**, hear a warm, slow-paced explanation in their native Indian language, and get ready-to-use formal English output or one-tap WhatsApp sharing whenever needed.

---

## Built with Wispr Flow

Sugam was conceived and built for the **Wispr Flow × Scaler Hackathon**, embracing the **"Talking, Not Typing"** philosophy at two levels:

1. **Product Design Philosophy:** Just as Wispr Flow eliminates typing friction for professionals, Sugam brings effortless voice interaction to Indian senior citizens—turning spoken regional queries into structured profile records, scam checks, scheme guidance, and polished formal English letters.
2. **Voice-First Development Workflow:** Wispr Flow desktop dictation was used throughout development in VS Code and AI-assisted workflows to dictate architectural specs, system prompts, debugging notes, senior-friendly UX copy, and project documentation hands-free.

---

## Key Capabilities & Smart Routing

Sugam automatically classifies every photo or voice query into a dedicated workflow and returns structured, senior-friendly outputs: **spoken regional audio**, **3 crisp bullet points**, **safety alert banners**, **copyable formal English text**, and **mandatory disclaimers**.

### 1. Photo Lo (Scan) — Multimodal Document Intelligence (`vision.py`)

| Category | What Sugam Does |
| :--- | :--- |
| **`MEDICINE_HEALTH`** | Checks the **expiry date first** against today's date (triggers a bold red `EXPIRED MEDICINE - DO NOT TAKE` banner if expired). Explains common use, dosage timing, and blood test/BP/sugar reports in plain language without diagnosing, paired with a mandatory doctor-consultation disclaimer and an English summary for doctors. |
| **`BANK_FORM`** | Explains what the form is for, lists required documents, and provides a numbered **box-by-box filling guide** (e.g., *"Box 1: Write your full name in capital letters"*) pre-assisted by the senior's locally saved profile. |
| **`BANK_SMS`** | Decodes confusing banking terms (`AMB Penalty`, `ECS/NACH Debit`, `UPI AutoPay`, `Lien`, `IMPS Cr/Dr`), clearly states whether money was **credited or debited**, the exact amount, why it happened, and the next step. |
| **`TRAVEL_TICKET`** | Reads IRCTC train tickets, booking SMS alerts, and boarding passes to clearly report booking status (`Confirmed` / `RAC` / `Waitlist`), coach & berth type (e.g., Lower Berth), departure date/time, and boarding station. |
| **`BILL_NEWSPAPER`** | Condenses electricity/utility bills into **3 spoken points** (Units consumed, Total amount, Due date) and summarizes newspaper clippings into 3 clear takeaways. |
| **`SCAM_SHIELD`** | Inspects suspicious SMS/WhatsApp screenshots for fake KYC alerts, account freeze threats, digital arrest scams, lottery lures, or shortened phishing links. Displays high-visibility `DANGER` (`SCAM ALERT - DO NOT CLICK OR SHARE OTP`) or `SAFE` banners. |
| **`GENERAL`** | Explains everyday labels, notices, and objects. Automatically detects blurry/dark/unreadable photos and politely asks the user to retake the image instead of guessing. |

### 2. Bolo (Speak) — Hands-Free Voice Assistant (`voice.py`)

| Category | What Sugam Does |
| :--- | :--- |
| **`FORMAL_LETTER`** | Drafts complete, polite, ready-to-copy **formal English applications and complaints** (e.g., blocking a lost ATM card, passbook reissue, electricity board complaints, housing society requests) pre-filled with the senior's saved name, phone, and address, while explaining the letter warmly in their spoken language. |
| **`PROFILE_VAULT`** | Saves and retrieves personal & family details (`name`, `age`, `phone`, `address`, `blood_group`, `family_name`, `family_phone`) strictly on the local device. Confirms saved details aloud and offers a one-tap **Check / Correct** button for easy edits. |
| **`GOVT_SCHEME`** | Answers questions on Indian senior citizen welfare schemes (e.g., Ayushman Bharat 70+, Senior Citizens Savings Scheme, pension & concessions) strictly grounded in a local verified `data/schemes.json` database—zero hallucinated amounts or eligibility rules. |
| **`MEDICINE_HEALTH`** | Helps seniors organize spoken symptoms into a clean English summary before a doctor's visit and answers follow-up questions about previously scanned reports or medicines. |
| **`SCAM_SHIELD`** | Evaluates suspicious phone calls, OTP requests, or threats described verbally and delivers immediate safety warnings. |
| **`GENERAL` + Memory Continuity** | Uses a rolling **7-item local conversation & scan history** (`data/history.json`) so seniors can ask natural follow-ups like *"What was my HbA1c in the blood report I just showed you?"* without re-uploading the photo. |

### 3. Senior-First Accessibility Features
- **Slow, Calm Regional Audio (`-8%` rate):** Every response is spoken aloud automatically using natural Indian neural voices, with a prominent **Firse Suno (Listen Again)** replay button.
- **Dynamic Language Switching:** Seniors can switch languages mid-conversation simply by saying *"Explain this in Gujarati"* or choosing from the top language selector.
- **One-Tap Family Sharing (`Family ko Bhejo`):** Shares clear summaries or alerts directly via WhatsApp so family members stay in the loop.
- **Copyable Formal English Card:** Dedicated **Copy** button for bank letters, form text, and doctor summaries.

---

## System Architecture & Multi-Model Resilience

During real-world testing, single-provider APIs can experience sudden `503 UNAVAILABLE` traffic spikes or latency delays—which breaks trust for senior users. Sugam implements a **hybrid Groq + Gemini multi-model fallback architecture** designed for **1–2 second voice latency** and **zero demo downtime**.

```text
┌──────────────────────────────────────────────────────────────────────────┐
│                 Senior-Friendly Web UI (HTML / CSS / JS)                 │
│   [ Photo Lo (Scan) ]  [ Bolo (Speak) ]  [ Firse Suno ]  [ WhatsApp ]    │
└───────────────────────────────────┬──────────────────────────────────────┘
                                    │ HTTP / Multipart Audio & Image
                                    ▼
┌──────────────────────────────────────────────────────────────────────────┐
│                        FastAPI Backend (backend/)                        │
├────────────────────────────────────┬─────────────────────────────────────┤
│         Voice Pipeline             │           Vision Pipeline           │
│     (backend/services/voice.py)    │     (backend/services/vision.py)    │
│                                    │                                     │
│  1. Audio STT:                     │  1. Image + Prompt + Local Context  │
│     Groq whisper-large-v3-turbo    │     (Profile + 7-item History)      │
│  2. Reasoning LLM (JSON):          │  2. Vision LLM (JSON):              │
│     Primary -> Groq                │     Gemini Flash Multi-Model Chain: │
│       • openai/gpt-oss-120b        │       • gemini-3.5-flash-lite       │
│       • openai/gpt-oss-20b         │       • gemini-3.1-flash-lite       │
│       • qwen/qwen3.8-27b           │       • gemini-3.5-flash            │
│     Backup  -> Gemini Flash Chain  │       • gemini-3.6 / 3.7 / 3.8      │
└──────────────────┬─────────────────┴──────────────────┬──────────────────┘
                   │                                    │
                   ▼                                    ▼
┌──────────────────────────────────────────────────────────────────────────┐
│                Privacy, Context & Grounding Layer                        │
│  • PII Output Masking (storage.py)   • Local Vault (data/profile.json)   │
│  • Verified Schemes (schemes.json)   • Rolling Memory (data/history.json)│
└───────────────────────────────────┬──────────────────────────────────────┘
                                    │
                                    ▼
┌──────────────────────────────────────────────────────────────────────────┐
│                  Speech Synthesis (edge-tts + Timeout)                   │
│  • Calm Indian Neural Voices (rate="-8%", 8-second asyncio timeout)      │
│  • Returns Base64 MP3 audio + structured JSON (bullets, alerts, English) │
└──────────────────────────────────────────────────────────────────────────┘
```

### Why This Architecture Is Hackathon & Production Ready
- **Sub-2-Second Voice Replies:** Routing voice reasoning to Groq (`openai/gpt-oss-120b`) avoids heavy traffic spikes on Vision endpoints while preserving high-quality multilingual Hindi/Gujarati/regional phrasing.
- **Automatic `503` / `429` / `404` Failover:** Both `voice.py` and `vision.py` iterate cleanly across verified fallback model chains (`GROQ_TEXT_MODELS` and `GEMINI_FALLBACK_MODELS` in `backend/config.py`) without crashing the user experience.
- **Non-Blocking TTS Safeguard:** `synthesize_speech_base64()` wraps Microsoft `edge-tts` in an `asyncio.wait_for(..., timeout=8.0)` guard so a slow TTS network call never hangs the text response.
- **Robust JSON Parsing:** Extracts and sanitizes structured JSON even if an upstream model wraps output in Markdown code fences.

---

## Privacy, Safety & Senior-First Guardrails

Senior citizens are among the most vulnerable targets for financial fraud and medical misinformation. Safety is built into Sugam at both the prompt and Python code layers:

1. **Dual-Layer PII Masking (`mask_sensitive_text`):** Full bank account numbers, government ID numbers, PAN, debit/credit card numbers, CVV, PINs, live OTPs, and full 10-digit PNRs are masked before storing history or returning output. Scanning an ATM card, CVV, or live OTP triggers an immediate `WARNING` alert reminding the senior never to share sensitive credentials.
2. **100% Local-Only Personal Data:** The Senior Profile Vault (`data/profile.json`) and 7-item rolling history (`data/history.json`) stay strictly on the local machine—no third-party cloud database is used to store personal details.
3. **No Guessing on Blurry Photos:** If medicine expiry dates, dosages, or bill amounts are unreadable or dark, Sugam refuses to hallucinate and displays `PHOTO SAAF NAHI HAI / RETAKE PHOTO`.
4. **Expiry-First Medical Check:** Every scanned medicine is checked against the system's current date (`date.today()`) before explaining usage. Sugam never prescribes medicines and always appends a doctor-consultation disclaimer.
5. **Grounded Government Schemes:** All scheme benefits, age thresholds, required documents, and application steps are served strictly from `data/schemes.json` to prevent fabricated financial advice.

---

## Supported Indian Languages & Neural Voices

Sugam supports **12 Indian languages** for comprehension and text generation, paired with calm, slightly slowed (`-8%`) regional Indian neural voices via `edge-tts`:

| Language | Neural Voice (`edge-tts`) |
| :--- | :--- |
| **Hindi** | `hi-IN-SwaraNeural` |
| **Gujarati** | `gu-IN-DhwaniNeural` |
| **Marathi** | `mr-IN-AarohiNeural` |
| **Tamil** | `ta-IN-PallaviNeural` |
| **Telugu** | `te-IN-ShrutiNeural` |
| **Bengali** | `bn-IN-TanishaaNeural` |
| **Kannada** | `kn-IN-SapnaNeural` |
| **Malayalam** | `ml-IN-SobhanaNeural` |
| **English (India)** | `en-IN-NeerjaNeural` |
| **Urdu** | `ur-IN-GulNeural` |
| **Punjabi, Odia, Assamese** | Supported for multilingual text & interactive explanations |

---

## Project Structure

```text
Sugam/
├── backend/
│   ├── main.py                  # FastAPI app, routes, static file serving & error handling
│   ├── config.py                # Env keys, Groq/Gemini fallback chains, TTS voices & paths
│   ├── models.py                # Pydantic schemas (ProfileData, SugamResponse, etc.)
│   └── services/
│       ├── voice.py             # Groq Whisper STT, Voice LLM router, edge-tts synthesis
│       ├── vision.py            # Gemini Flash multimodal document/report/scam analyzer
│       ├── schemes.py           # Age-filtered lookup over verified Indian govt schemes
│       └── storage.py           # Local JSON profile vault, 7-item history & PII masking
├── data/
│   ├── schemes.json             # Verified senior citizen government schemes dataset
│   ├── profile.json             # Local-only saved senior profile (auto-updated via voice/UI)
│   └── history.json             # Local rolling 7-item masked scan & chat history
├── frontend/
│   ├── index.html               # Accessible 2-button senior UI
│   ├── styles.css               # High-contrast, large-font styling & alert banners
│   └── app.js                   # Audio recording, camera/file upload, audio playback & WhatsApp share
├── tests/                       # Pytest unit test suite (privacy masking, schemes, storage, etc.)
├── requirements.txt             # Python dependencies
├── .env                         # API keys (git-ignored)
└── README.md                    # Project documentation
```

---

## Technology Stack

| Layer | Technology |
| :--- | :--- |
| **Backend Framework** | Python 3.10+, FastAPI, Uvicorn, Pydantic |
| **Speech-to-Text (STT)** | Groq API (`whisper-large-v3-turbo`) |
| **Voice Intelligence LLM** | Groq API (`openai/gpt-oss-120b`, `openai/gpt-oss-20b`, `qwen/qwen3.8-27b`) + Gemini Flash Fallback |
| **Vision & Document AI** | Google GenAI SDK (`google-genai`) — Gemini Flash Multi-Model Fallback Chain |
| **Text-to-Speech (TTS)** | Microsoft `edge-tts` (Indian Neural Voices) |
| **Frontend** | Vanilla HTML5, CSS3, JavaScript (Web MediaRecorder API, Audio Playback) |
| **Local Storage** | Local JSON Vault & Rolling Masked Memory |
| **Testing** | `pytest` |

---

## Local Setup & Running the App

### Quick Start with Docker (Recommended)
```bash
docker compose up --build
```
Open `http://localhost:8000` in your browser. Works out of the box without a `.env` file (add `GEMINI_API_KEY` and `GROQ_API_KEY` in `.env` using `.env.example` to enable live AI calls).

### Prerequisites
- Python **3.10+** installed

### Prerequisites
- Python **3.10+** installed
- A valid **Groq API Key** (`GROQ_API_KEY`)
- A valid **Google Gemini API Key** (`GEMINI_API_KEY`)
- A browser with microphone permission (Chrome / Edge recommended)

### 1. Clone the Repository
```bash
git clone <your-repo-url>
cd Sugam
```

### 2. Create and Activate a Virtual Environment

**Windows (Command Prompt):**
```cmd
python -m venv .venv
.\.venv\Scripts\activate
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Create a `.env` file in the root directory:
```env
GEMINI_API_KEY=your_google_gemini_api_key_here
GROQ_API_KEY=your_groq_api_key_here
```

### 5. Start the FastAPI Server
```bash
python -m uvicorn backend.main:app --reload
```

Open your browser and visit:
```text
[http://127.0.0.1:8000](http://127.0.0.1:8000)
```

---

## Running Automated Tests

Verify privacy masking, local storage, scheme retrieval, and core backend logic using `pytest`:

```bash
python -m pytest -v
```

Expected output: All unit tests passing (`6 passed`).

---

## End-to-End Demo Walkthrough

To experience all core capabilities of Sugam in under 3 minutes:

1. **Local Voice Vault (`Bolo`):**
   - Say: *"Mera naam Rameshbhai Patel hai, meri umar 72 saal hai, blood group O positive hai aur main Ahmedabad mein rehta hoon, save kar lo."*
   - **Result:** Saves details locally, confirms aloud in Hindi, and displays the **Check / Correct** chip.

2. **Medical Report Scan (`Photo Lo` + `Bolo`):**
   - Upload a blood test report and ask: *"Is report mein kya likha hai? Mera sugar aur cholesterol normal hai ya badha hua hai?"*
   - **Result:** Classifies as `MEDICINE_HEALTH`, reads exact values (`Fasting Sugar`, `HbA1c`, `Cholesterol`) in warm Hindi, shows a formal English doctor summary, and displays the medical disclaimer.

3. **Memory Continuity Without Re-Uploading (`Bolo`):**
   - Remove the photo preview and ask: *"Abhi jo maine blood report dikhayi thi, usmein mera HbA1c kitna aaya tha?"*
   - **Result:** Recalls the exact reading from local rolling history (`data/history.json`).

4. **Formal English Letter Drafting (`Bolo`):**
   - Say: *"SBI bank manager ko English mein application likh do ki mera ATM card kho gaya hai, block kar dein."*
   - **Result:** Explains the letter in Hindi and generates a clean, pre-filled, one-tap copyable English bank application.

5. **Scam Shield & Verified Govt Schemes (`Photo Lo` / `Bolo`):**
   - Upload a fake KYC SMS screenshot for an instant red `SCAM ALERT` banner, or ask *"70 saal se upar ke buzurgon ke liye kaunsi sarkari health scheme hai?"* for verified Ayushman Bharat guidance.

---

## Future Roadmap

- **Installable Mobile PWA:** Add a one-tap Home Screen install flow with offline caching for saved profile details and past summaries.
- **Emergency One-Tap Call / SOS:** Direct family escalation button triggered automatically when a high-risk scam or expired medicine alert is detected.
- **Regional Voice Coverage Expansion:** Add dedicated neural TTS voices for Punjabi, Odia, and Assamese alongside current regional voices.
- **WhatsApp Companion Mode:** Allow senior citizens to forward suspicious messages or bills directly to a Sugam WhatsApp number for instant voice-note replies.

---

*Built with care for Indian senior citizens — making everyday technology calm, safe, and truly **Sugam** (effortless).*