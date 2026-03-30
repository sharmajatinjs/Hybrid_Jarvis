import os
import logging
import speech_recognition as sr
from groq import Groq
import config

logger = logging.getLogger(__name__)

# Groq client for Whisper transcription
_client = Groq(api_key=config.GROQ_API_KEY) if config.GROQ_API_KEY else None

def wait_for_wake_word() -> bool:
    """
    Passively listens using Google's free STT until the wake word is detected.
    Returns True when wake word is heard.
    """
    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 300
    recognizer.dynamic_energy_threshold = True

    print(f"\n[STANDBY] Say '{config.WAKE_WORD.upper()}' to activate...")

    while True:
        try:
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.3)
                audio = recognizer.listen(source, timeout=10, phrase_time_limit=4)

            # Use Google's free STT just for wake word — saves Groq API calls
            text = recognizer.recognize_google(audio).lower()
            logger.debug(f"Wake word check: '{text}'")

            if config.WAKE_WORD.lower() in text:
                print(f"[WAKE] '{config.WAKE_WORD.upper()}' detected! Activating...")
                return True

        except sr.WaitTimeoutError:
            continue  
        except sr.UnknownValueError:
            continue  
        except Exception as e:
            logger.error(f"Wake word listener error: {e}")
            continue

def listen(wait_for_wake=False) -> str:
    """
    Listens for a user command.
    If wait_for_wake is True, it waits for 'Jarvis' first.
    Otherwise, it stays active and listens directly.
    """
    if wait_for_wake and config.WAKE_WORD_ENABLED:
        wait_for_wake_word()

    return _record_and_transcribe()

def _record_and_transcribe() -> str:
    """Record audio from mic and transcribe with Groq Whisper."""
    recognizer = sr.Recognizer()
    recognizer.pause_threshold = 2.0  # Wait 2s after speech ends before processing

    print("\n[LISTENING] Go ahead, I'm all ears...")

    try:
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio = recognizer.listen(source, timeout=10, phrase_time_limit=20)
    except sr.WaitTimeoutError:
        logger.debug("No speech detected within timeout.")
        return ""
    except Exception as e:
        logger.error(f"Microphone error: {e}")
        return ""

    return _transcribe_audio(audio)

def _transcribe_audio(audio: sr.AudioData) -> str:
    """Save audio to temp file and transcribe via Groq Whisper API."""
    if not _client:
        logger.error("Groq client not initialized — cannot transcribe.")
        return ""

    temp_file = config.TEMP_AUDIO_FILE

    try:
        with open(temp_file, "wb") as f:
            f.write(audio.get_wav_data())

        print("[PROCESS] Transcribing your command...")

        with open(temp_file, "rb") as f:
            transcription = _client.audio.transcriptions.create(
                file=(temp_file, f.read()),
                model=config.ONLINE_STT_MODEL,
                response_format="json",
            )

        text = transcription.text.strip()
        logger.info(f"Transcribed: '{text}'")
        return text

    except Exception as e:
        logger.error(f"Transcription failed: {e}")
        return ""

    finally:
        if os.path.exists(temp_file):
            os.remove(temp_file)