const photoInput = document.getElementById("photoInput");
const photoLabel = document.getElementById("photoLabel");
const speakBtn = document.getElementById("speakBtn");
const micIcon = document.getElementById("micIcon");
const micLabel = document.getElementById("micLabel");
const micSub = document.getElementById("micSub");
const languageSelect = document.getElementById("languageSelect");
const statusBox = document.getElementById("statusBox");
const errorBox = document.getElementById("errorBox");
const errorText = document.getElementById("errorText");
const closeErrorBtn = document.getElementById("closeErrorBtn");
const previewBar = document.getElementById("previewBar");
const previewImg = document.getElementById("previewImg");
const clearPhotoBtn = document.getElementById("clearPhotoBtn");
const resultCard = document.getElementById("resultCard");
const alertBanner = document.getElementById("alertBanner");
const profileSavedChip = document.getElementById("profileSavedChip");
const editSavedProfileBtn = document.getElementById("editSavedProfileBtn");
const transcriptBox = document.getElementById("transcriptBox");
const categoryBadge = document.getElementById("categoryBadge");
const spokenReply = document.getElementById("spokenReply");
const bulletList = document.getElementById("bulletList");
const englishBox = document.getElementById("englishBox");
const formalEnglishText = document.getElementById("formalEnglishText");
const disclaimerBox = document.getElementById("disclaimerBox");
const replayBtn = document.getElementById("replayBtn");
const copyEnglishBtn = document.getElementById("copyEnglishBtn");
const whatsappBtn = document.getElementById("whatsappBtn");

const vaultModal = document.getElementById("vaultModal");
const openVaultBtn = document.getElementById("openVaultBtn");
const closeVaultBtn = document.getElementById("closeVaultBtn");
const vaultForm = document.getElementById("vaultForm");

const UI_LABELS = {
  Hindi: { photo: "Photo Lo (Scan)", speak: "Bolo (Speak)", listening: "Sun raha hoon...", stopHint: "Bolne ke baad yahan dabayein", replay: "🔊 Firse Suno", whatsapp: "📲 Family ko Bhejo (WhatsApp)" },
  Gujarati: { photo: "Photo Lo (Scan)", speak: "Bolo (Speak)", listening: "Sambhalu chhu...", stopHint: "Boli ne ahi dabavo", replay: "🔊 Fari Sambhalo", whatsapp: "📲 Family ne Moklo (WhatsApp)" },
  Marathi: { photo: "Photo Ghya (Scan)", speak: "Bola (Speak)", listening: "Aikat aahe...", stopHint: "Bolun jhalyavar ithe daba", replay: "🔊 Punha Aika", whatsapp: "📲 Family la Pathva (WhatsApp)" },
  Tamil: { photo: "Photo Edu (Scan)", speak: "Pesungal (Speak)", listening: "Ketkiren...", stopHint: "Pesi mudithathum azhuthavum", replay: "🔊 Meendum Kelungal", whatsapp: "📲 Family-ku Anuppu (WhatsApp)" },
  Telugu: { photo: "Photo Teeyandi (Scan)", speak: "Matladandi (Speak)", listening: "Vintunnanu...", stopHint: "Matladaka ikkada nokkandi", replay: "🔊 Malli Vinandi", whatsapp: "📲 Family-ki Pampandi (WhatsApp)" },
  Bengali: { photo: "Photo Tulun (Scan)", speak: "Bolun (Speak)", listening: "Shunchi...", stopHint: "Bola shesh hole ekhane tipun", replay: "🔊 Abar Shunun", whatsapp: "📲 Family-ke Pathan (WhatsApp)" },
  Kannada: { photo: "Photo Tege (Scan)", speak: "Matanadi (Speak)", listening: "Keluttiddene...", stopHint: "Matanadida mele illi otti", replay: "🔊 Matte Keli", whatsapp: "📲 Family-ge Kalisi (WhatsApp)" },
  Malayalam: { photo: "Photo Edukku (Scan)", speak: "Samsarikku (Speak)", listening: "Kelkkunnu...", stopHint: "Samsaricha shesham ivide amarathu", replay: "🔊 Veendum Kelkku", whatsapp: "📲 Family-kku Ayakku (WhatsApp)" },
  English: { photo: "Scan Photo", speak: "Tap to Speak", listening: "Listening...", stopHint: "Tap again when finished", replay: "🔊 Listen Again", whatsapp: "📲 Send to Family (WhatsApp)" },
};

const LANG_CODES = {
  Hindi: "hi-IN",
  Gujarati: "gu-IN",
  Marathi: "mr-IN",
  Tamil: "ta-IN",
  Telugu: "te-IN",
  Bengali: "bn-IN",
  Kannada: "kn-IN",
  Malayalam: "ml-IN",
  English: "en-IN",
};

let selectedPhotoFile = null;
let mediaRecorder = null;
let audioChunks = [];
let isRecording = false;
let isAnalyzingPhoto = false;
let currentAudio = null;
let audioPlayToken = 0;
let lastResponse = null;
let cachedProfile = {};

function getLabels() {
  return UI_LABELS[languageSelect.value] || UI_LABELS.English;
}

function applyLocalizedLabels() {
  const l = getLabels();
  photoLabel.textContent = l.photo;
  if (!isRecording) {
    micLabel.textContent = l.speak;
  }
  replayBtn.textContent = l.replay;
  whatsappBtn.textContent = l.whatsapp;
}

function showError(message) {
  errorText.textContent = message;
  errorBox.classList.remove("hidden");
}

function hideError() {
  errorBox.classList.add("hidden");
}

closeErrorBtn.addEventListener("click", hideError);

function setLoading(show, text = "Samajh raha hoon... kripya intezaar karein...") {
  statusBox.textContent = text;
  statusBox.classList.toggle("hidden", !show);
}

function stopAllAudio() {
  if ("speechSynthesis" in window) {
    window.speechSynthesis.cancel();
  }
  if (currentAudio) {
    currentAudio.pause();
    currentAudio.currentTime = 0;
    currentAudio = null;
  }
}

function playAudioFromBase64(base64, fallbackText) {
  const token = ++audioPlayToken;
  stopAllAudio();

  if (base64) {
    const audio = new Audio(`data:audio/mp3;base64,${base64}`);
    currentAudio = audio;
    audio.play().catch((err) => {
      if (token !== audioPlayToken || (err && err.name === "AbortError")) return;
      speakBrowserFallback(fallbackText, token);
    });
  } else {
    speakBrowserFallback(fallbackText, token);
  }
}

function speakBrowserFallback(text, token = audioPlayToken) {
  if (!("speechSynthesis" in window) || !text || token !== audioPlayToken) return;
  window.speechSynthesis.cancel();
  const utter = new SpeechSynthesisUtterance(text);
  utter.lang = LANG_CODES[languageSelect.value] || "hi-IN";
  utter.rate = 0.88;
  window.speechSynthesis.speak(utter);
}

function compressImageIfNeeded(file, maxWidth = 1024, quality = 0.82) {
  return new Promise((resolve) => {
    if (!file || file.size <= 350 * 1024) {
      resolve(file);
      return;
    }
    const img = new Image();
    const url = URL.createObjectURL(file);
    img.onload = () => {
      URL.revokeObjectURL(url);
      let { width, height } = img;
      if (width > maxWidth) {
        height = Math.round((height * maxWidth) / width);
        width = maxWidth;
      }
      const canvas = document.createElement("canvas");
      canvas.width = width;
      canvas.height = height;
      const ctx = canvas.getContext("2d");
      if (!ctx) {
        resolve(file);
        return;
      }
      ctx.drawImage(img, 0, 0, width, height);
      canvas.toBlob(
        (blob) => {
          if (!blob) {
            resolve(file);
            return;
          }
          resolve(new File([blob], "photo.jpg", { type: "image/jpeg" }));
        },
        "image/jpeg",
        quality
      );
    };
    img.onerror = () => {
      URL.revokeObjectURL(url);
      resolve(file);
    };
    img.src = url;
  });
}

function renderResult(data) {
  hideError();
  lastResponse = data;
  resultCard.classList.remove("hidden");
  categoryBadge.textContent = (data.category || "GENERAL").replace("_", " ");
  spokenReply.textContent = data.spoken_reply || "";

  if (data.language && [...languageSelect.options].some((o) => o.value === data.language)) {
    languageSelect.value = data.language;
    applyLocalizedLabels();
  }

  profileSavedChip.classList.toggle("hidden", !data.profile_updated);
  if (data.profile_updated) {
    loadProfile();
  }

  if (data.transcript) {
    transcriptBox.textContent = `Aapne kaha: "${data.transcript}"`;
    transcriptBox.classList.remove("hidden");
  } else {
    transcriptBox.classList.add("hidden");
  }

  if (data.alert_banner) {
    alertBanner.textContent = data.alert_banner;
    alertBanner.classList.remove("hidden", "bg-red-700", "bg-emerald-700", "bg-amber-500", "text-white", "text-slate-950");
    if (data.alert_level === "DANGER") {
      alertBanner.classList.add("bg-red-700", "text-white");
    } else if (data.alert_level === "SAFE") {
      alertBanner.classList.add("bg-emerald-700", "text-white");
    } else {
      alertBanner.classList.add("bg-amber-500", "text-slate-950");
    }
  } else {
    alertBanner.classList.add("hidden");
  }

  bulletList.innerHTML = "";
  (data.bullets || []).forEach((b) => {
    const li = document.createElement("li");
    li.textContent = b;
    bulletList.appendChild(li);
  });

  if (data.formal_english) {
    formalEnglishText.textContent = data.formal_english;
    englishBox.classList.remove("hidden");
  } else {
    englishBox.classList.add("hidden");
  }

  if (data.disclaimer) {
    disclaimerBox.textContent = data.disclaimer;
    disclaimerBox.classList.remove("hidden");
  } else {
    disclaimerBox.classList.add("hidden");
  }

  playAudioFromBase64(data.audio_base64, data.spoken_reply);
}

// Language switch updates localized button labels
languageSelect.addEventListener("change", applyLocalizedLabels);

// 1. Photo Capture / Upload Flow
photoInput.addEventListener("change", async (e) => {
  const file = e.target.files[0];
  if (!file || isAnalyzingPhoto) return;
  isAnalyzingPhoto = true;
  hideError();
  stopAllAudio();

  previewImg.src = URL.createObjectURL(file);
  previewBar.classList.remove("hidden");

  setLoading(true, "Photo padh raha hoon... ek pal rukiye...");
  try {
    const readyFile = await compressImageIfNeeded(file);
    selectedPhotoFile = readyFile;

    const formData = new FormData();
    formData.append("image", readyFile);
    formData.append("language", languageSelect.value);

    const res = await fetch("/api/analyze-image", { method: "POST", body: formData });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Photo analysis failed.");
    renderResult(data);
  } catch (err) {
    showError("Error: " + err.message);
  } finally {
    setLoading(false);
    isAnalyzingPhoto = false;
  }
});

clearPhotoBtn.addEventListener("click", () => {
  selectedPhotoFile = null;
  photoInput.value = "";
  previewBar.classList.add("hidden");
});

// 2. Voice Recording Flow (Tap to Start, Tap to Stop)
speakBtn.addEventListener("click", async () => {
  const l = getLabels();
  if (!isRecording) {
    hideError();
    stopAllAudio();
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const mimeType = MediaRecorder.isTypeSupported("audio/webm") ? "audio/webm" : "";
      mediaRecorder = mimeType ? new MediaRecorder(stream, { mimeType }) : new MediaRecorder(stream);
      audioChunks = [];
      mediaRecorder.ondataavailable = (e) => {
        if (e.data && e.data.size > 0) audioChunks.push(e.data);
      };
      mediaRecorder.onstop = async () => {
        stream.getTracks().forEach((t) => t.stop());
        const blobType = mimeType || "audio/webm";
        const blob = new Blob(audioChunks, { type: blobType });
        await sendVoiceInteraction(blob);
      };
      mediaRecorder.start();
      isRecording = true;
      speakBtn.classList.replace("bg-emerald-700", "bg-red-600");
      micIcon.textContent = "⏹️";
      micLabel.textContent = l.listening;
      micSub.textContent = l.stopHint;
    } catch {
      showError("Microphone permission allow kijiye taaki aap bol sakein.");
    }
  } else {
    mediaRecorder.stop();
    isRecording = false;
    speakBtn.classList.replace("bg-red-600", "bg-emerald-700");
    micIcon.textContent = "🎙️";
    micLabel.textContent = l.speak;
    micSub.textContent = "Schemes, Form, Help";
  }
});

async function sendVoiceInteraction(audioBlob) {
  const formData = new FormData();
  formData.append("audio", audioBlob, "speech.webm");
  formData.append("language", languageSelect.value);
  if (selectedPhotoFile) {
    formData.append("image", selectedPhotoFile);
  }

  setLoading(true, "Aapki baat samajh raha hoon...");
  try {
    const res = await fetch("/api/voice-interact", { method: "POST", body: formData });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Voice request failed.");
    renderResult(data);
  } catch (err) {
    showError("Error: " + err.message);
  } finally {
    setLoading(false);
  }
}

// 3. Replay, Copy & 1-Tap WhatsApp Family Share
replayBtn.addEventListener("click", () => {
  if (lastResponse) {
    playAudioFromBase64(lastResponse.audio_base64, lastResponse.spoken_reply);
  }
});

copyEnglishBtn.addEventListener("click", () => {
  navigator.clipboard.writeText(formalEnglishText.textContent || "");
  copyEnglishBtn.textContent = "Copied!";
  setTimeout(() => (copyEnglishBtn.textContent = "Copy"), 1500);
});

whatsappBtn.addEventListener("click", () => {
  const familyPhone = (cachedProfile.family_phone || "").replace(/\D/g, "");
  let msg = "Namaste, Sugam app se bheja gaya message:\n";
  if (lastResponse) {
    if (lastResponse.alert_banner) msg += `\n[${lastResponse.alert_banner}]\n`;
    msg += `\n${lastResponse.spoken_reply}\n`;
    if (lastResponse.formal_english) {
      msg += `\nEnglish Summary:\n${lastResponse.formal_english}`;
    }
  } else {
    msg += "Mujhe madad chahiye, kripya call kijiye.";
  }
  const baseUrl = familyPhone ? `https://wa.me/${familyPhone}` : "https://wa.me/";
  window.open(`${baseUrl}?text=${encodeURIComponent(msg)}`, "_blank");
});

// 4. Local Profile Vault Modal
async function loadProfile() {
  try {
    const res = await fetch("/api/profile");
    if (!res.ok) return;
    cachedProfile = await res.json();
    document.getElementById("pName").value = cachedProfile.name || "";
    document.getElementById("pAge").value = cachedProfile.age || "";
    document.getElementById("pPhone").value = cachedProfile.phone || "";
    document.getElementById("pAddress").value = cachedProfile.address || "";
    document.getElementById("pBlood").value = cachedProfile.blood_group || "";
    document.getElementById("pFamName").value = cachedProfile.family_name || "";
    document.getElementById("pFamPhone").value = cachedProfile.family_phone || "";
    if (cachedProfile.preferred_language && [...languageSelect.options].some((o) => o.value === cachedProfile.preferred_language)) {
      languageSelect.value = cachedProfile.preferred_language;
      applyLocalizedLabels();
    }
  } catch {
    // Ignore initial profile fetch errors silently
  }
}

function openVaultModal() {
  loadProfile();
  vaultModal.classList.remove("hidden");
}

openVaultBtn.addEventListener("click", openVaultModal);
editSavedProfileBtn.addEventListener("click", openVaultModal);
closeVaultBtn.addEventListener("click", () => vaultModal.classList.add("hidden"));

vaultForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const payload = {
    name: document.getElementById("pName").value.trim(),
    age: document.getElementById("pAge").value ? Number(document.getElementById("pAge").value) : null,
    phone: document.getElementById("pPhone").value.trim(),
    address: document.getElementById("pAddress").value.trim(),
    blood_group: document.getElementById("pBlood").value.trim(),
    family_name: document.getElementById("pFamName").value.trim(),
    family_phone: document.getElementById("pFamPhone").value.trim(),
    preferred_language: languageSelect.value,
  };
  try {
    const res = await fetch("/api/profile", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (!res.ok) throw new Error("Details save nahi ho payi.");
    cachedProfile = payload;
    vaultModal.classList.add("hidden");
  } catch (err) {
    showError(err.message);
  }
});

applyLocalizedLabels();
loadProfile();