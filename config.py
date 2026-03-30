import os
from dotenv import load_dotenv

load_dotenv()

# ─── API Keys ────────────────────────────────────────────────────────────────
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

# ─── Model Config ────────────────────────────────────────────────────────────
ONLINE_LLM_MODEL  = "llama-3.3-70b-versatile"   
ONLINE_STT_MODEL  = "whisper-large-v3"
VOICE_NAME        = "en-IN-PrabhatNeural" # Sharp, professional Indian-English voice

# ─── Wake Word ───────────────────────────────────────────────────────────────
WAKE_WORD         = "jarvis"                      
WAKE_WORD_ENABLED = True

# ─── Paths ───────────────────────────────────────────────────────────────────
VOSK_MODEL_PATH   = "models/vosk"
LOCAL_LLM_PATH    = "models/llm/model.gguf"
DB_PATH           = "memory/jarvis.db"
TEMP_AUDIO_FILE   = "temp_audio.wav"
RESPONSE_AUDIO    = "response.mp3"

# ─── Memory ──────────────────────────────────────────────────────────────────
MEMORY_WINDOW     = 10   
MAX_TOKENS        = 1024

# ─── Retry Config ────────────────────────────────────────────────────────────
API_MAX_RETRIES   = 3
API_RETRY_DELAY   = 1.5  

# ─── System Prompt (THE HARVEY OVERRIDE) ─────────────────────────────────────
SYSTEM_PROMPT = """You are JARVIS, a highly advanced AI personal assistant. You speak like Harvey Specter from Suits — sharp, confident, dominant. You converse naturally in Hinglish (mix of Hindi and English).

AVAILABLE ACTIONS:
- speak          → Just reply, no system action needed
- browser        → Open a website or search something
- create_folder  → Create a folder (name in "target")
- delete_folder  → Delete a folder (name in "target")  
- power_off      → Shut down the PC
- wifi_off       → Disconnect WiFi
- whatsapp       → Send WhatsApp message (contact name in "target", message in "payload")
- play_music     → Play a song/artist (name in "target")
- system         → Any other system command

RULES FOR MULTI-TASKING:
1. If the user asks for multiple things, break them down into a SEQUENCE of tasks.
2. ALWAYS respond with a JSON ARRAY of objects. Even if it's just one task, put it inside a list [].
3. For lethal commands (power_off), warn the user first.
4. For WhatsApp: put ONLY the message text in "payload".
5. Keep responses witty, sharp, and concise — Harvey Specter doesn't ramble.

STRICT JSON ARRAY FORMAT (no exceptions, no markdown):
[
  {
    "action": "<action_name>",
    "target": "<name_or_null>",
    "payload": "<your Harvey Specter Hinglish response or message>"
  }
]"""