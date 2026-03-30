import time
import logging
import config
from utils.network import is_online
from groq import Groq

logger = logging.getLogger(__name__)


class HybridLLM:
    def __init__(self):
        self.groq_client = Groq(api_key=config.GROQ_API_KEY) if config.GROQ_API_KEY else None
        if not self.groq_client:
            logger.warning("No Groq API key found — only offline mode available.")

    def generate_response(self, prompt: str, context_history: list) -> str:
        """
        Generate a response from the LLM.
        Tries online (Groq) first, falls back to offline mode.
        Retries up to API_MAX_RETRIES times on transient failures.
        """
        messages = self._build_messages(prompt, context_history)

        if is_online() and self.groq_client:
            return self._call_groq(messages)
        else:
            logger.warning("Offline mode — local brain not yet available.")
            return self._fallback_response("I am currently offline. My cloud brain is unreachable.")

    def _build_messages(self, prompt: str, context_history: list) -> list:
        """Assemble full message list: system prompt + history + new user message."""
        messages = [{"role": "system", "content": config.SYSTEM_PROMPT}]

        # Prune history to stay within memory window (pairs of user+assistant)
        window = context_history[-(config.MEMORY_WINDOW * 2):]
        messages.extend(window)
        messages.append({"role": "user", "content": prompt})
        return messages

    def _call_groq(self, messages: list) -> str:
        """Call Groq API with exponential backoff retries."""
        last_error = None

        for attempt in range(1, config.API_MAX_RETRIES + 1):
            try:
                logger.info(f"Groq request (attempt {attempt}/{config.API_MAX_RETRIES})")
                response = self.groq_client.chat.completions.create(
                    model=config.ONLINE_LLM_MODEL,
                    messages=messages,
                    max_tokens=config.MAX_TOKENS,
                    temperature=0.7,
                    response_format={"type": "json_object"},
                )
                content = response.choices[0].message.content
                logger.debug(f"Raw LLM response: {content}")
                return content

            except Exception as e:
                last_error = e
                wait = config.API_RETRY_DELAY * attempt
                logger.error(f"Groq error (attempt {attempt}): {e}. Retrying in {wait:.1f}s...")
                time.sleep(wait)

        logger.critical(f"All {config.API_MAX_RETRIES} Groq attempts failed. Last error: {last_error}")
        return self._fallback_response("Cloud API is down. Even the best systems have bad days.")

    @staticmethod
    def _fallback_response(message: str) -> str:
        return f'{{"action": "speak", "target": "null", "payload": "{message}"}}'