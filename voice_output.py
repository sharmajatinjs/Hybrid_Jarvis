import asyncio
import os
import time
import logging
import pygame
import edge_tts
import config

logger = logging.getLogger(__name__)

# Track whether JARVIS is currently speaking (for interrupt support)
_is_speaking = False


def speak(text: str) -> None:
    """
    Converts text to speech using Edge TTS and plays it.
    Uses the edge-tts Python API (NOT os.system) — safe, fast, no shell injection.
    """
    if not text or not text.strip():
        return

    print(f"\n[JARVIS] {text}")

    try:
        # Generate audio file asynchronously, then play synchronously
        asyncio.run(_generate_audio(text, config.RESPONSE_AUDIO))
        _play_audio(config.RESPONSE_AUDIO)
    except Exception as e:
        logger.error(f"Speech failed: {e}")
        # Silent fail — JARVIS already printed the text above
    finally:
        _cleanup_audio(config.RESPONSE_AUDIO)


async def _generate_audio(text: str, output_path: str) -> None:
    """Generate TTS audio file using edge-tts Python API (no shell involved)."""
    communicate = edge_tts.Communicate(text=text, voice=config.VOICE_NAME)
    await communicate.save(output_path)
    logger.debug(f"Audio generated: {output_path}")


def _play_audio(audio_file: str) -> None:
    """Play audio file using pygame and block until playback completes."""
    global _is_speaking

    if not os.path.exists(audio_file):
        logger.error(f"Audio file not found: {audio_file}")
        return

    try:
        pygame.mixer.init()
        pygame.mixer.music.load(audio_file)
        pygame.mixer.music.play()

        _is_speaking = True
        while pygame.mixer.music.get_busy():
            time.sleep(0.05)

    except Exception as e:
        logger.error(f"Audio playback error: {e}")
    finally:
        _is_speaking = False
        try:
            pygame.mixer.quit()
        except Exception:
            pass


def stop_speaking() -> None:
    """Interrupt JARVIS mid-speech."""
    global _is_speaking
    try:
        if pygame.mixer.get_init():
            pygame.mixer.music.stop()
            _is_speaking = False
            logger.info("Speech interrupted.")
    except Exception as e:
        logger.error(f"Could not stop speech: {e}")


def _cleanup_audio(audio_file: str) -> None:
    """Remove temp audio file after playback."""
    try:
        if os.path.exists(audio_file):
            os.remove(audio_file)
    except Exception as e:
        logger.warning(f"Could not delete audio file: {e}")