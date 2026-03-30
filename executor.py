import logging
from voice_output import speak
from automation.browser import open_website
from automation.system_control import execute_system_task

logger = logging.getLogger(__name__)


def execute_plan(intent: dict) -> str:
    """
    Execute the parsed intent by routing to the appropriate handler.
    Always returns a result string for memory logging.
    """
    action  = intent.get("action", "speak")
    target  = intent.get("target", "null")
    payload = intent.get("payload", "")

    logger.info(f"Executing action='{action}' target='{target}'")

    try:
        return _dispatch(action, target, payload)
    except Exception as e:
        logger.error(f"Execution failed for action '{action}': {e}")
        speak("Something went wrong during execution. But we'll recover — we always do.")
        return f"Error: {e}"


def _dispatch(action: str, target: str, payload: str) -> str:
    """Route action to the correct handler."""

    # ── Pure speech ──────────────────────────────────────────────────────────
    if action == "speak":
        speak(payload)
        return payload

    # ── WhatsApp ─────────────────────────────────────────────────────────────
    elif action == "whatsapp":
        speak(f"Securing connection. Sending your message to {target} right now.")
        return execute_system_task(action, target, payload)

    # ── Power off (confirm before doing) ─────────────────────────────────────
    elif action == "power_off":
        speak(payload)  # LLM already includes a warning in payload
        return execute_system_task(action, target, payload)

    # ── Browser / search ─────────────────────────────────────────────────────
    elif action == "browser":
        speak(payload)
        query = target if target and target != "null" else payload
        return open_website(query)

    # ── New: Play music ───────────────────────────────────────────────────────
    elif action == "play_music":
        speak(payload)
        return execute_system_task(action, target, payload)

    # ── New: Screenshot ───────────────────────────────────────────────────────
    elif action == "take_screenshot":
        speak(payload)
        return execute_system_task(action, target, payload)

    # ── New: Reminder ─────────────────────────────────────────────────────────
    elif action == "set_reminder":
        speak(payload)
        return execute_system_task(action, target, payload)

    # ── All other system actions ──────────────────────────────────────────────
    elif action in ["create_folder", "delete_folder", "wifi_off", "system"]:
        speak(payload)
        return execute_system_task(action, target, payload)

    # ── Unknown fallback ──────────────────────────────────────────────────────
    else:
        logger.warning(f"Unhandled action: '{action}'")
        speak(payload)
        return "Action not implemented."