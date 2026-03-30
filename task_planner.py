import json
import re
import logging

logger = logging.getLogger(__name__)

VALID_ACTIONS = {
    "speak", "browser", "create_folder", "delete_folder",
    "power_off", "wifi_off", "whatsapp", "play_music",
    "set_reminder", "take_screenshot", "system"
}

def parse_intent(llm_response: str) -> list:
    """
    Parse the LLM's JSON response into a LIST of intent dicts.
    """
    if not llm_response or not llm_response.strip():
        logger.warning("Empty LLM response received.")
        return [_fallback_intent("I received an empty response. Let me try again.")]

    try:
        parsed_data = json.loads(llm_response.strip())
    except json.JSONDecodeError:
        try:
            match = re.search(r'\[.*\]|\{.*\}', llm_response, re.DOTALL)
            if match:
                parsed_data = json.loads(match.group())
            else:
                raise ValueError("No JSON found in regex.")
        except Exception as e:
            logger.error(f"Could not parse LLM response: {llm_response[:200]}")
            return [_fallback_intent("I had a momentary lapse in parsing. Say that again?")]

    # Force it into a list if the LLM hallucinated a single dictionary
    if isinstance(parsed_data, dict):
        parsed_data = [parsed_data]
        
    if not isinstance(parsed_data, list):
        return [_fallback_intent("Data structure failed. I need a clear sequence.")]

    # Validate and normalize every task in the array
    normalized_list = []
    for intent in parsed_data:
        normalized_list.append(_validate_and_normalize(intent))
        
    return normalized_list

def _validate_and_normalize(intent: dict) -> dict:
    action = intent.get("action", "speak").lower().strip()
    if action not in VALID_ACTIONS:
        logger.warning(f"Unknown action '{action}' — defaulting to 'speak'.")
        action = "speak"

    return {
        "action": action,
        "target": intent.get("target") or "null",
        "payload": intent.get("payload") or "Consider it done.",
    }

def _fallback_intent(message: str) -> dict:
    return {"action": "speak", "target": "null", "payload": message}