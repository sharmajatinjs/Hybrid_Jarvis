import logging
import signal
import sys
from memory.db import init_db, save_memory, get_recent_memory
from voice_input import listen
from voice_output import speak, stop_speaking
from llm_engine import HybridLLM
from task_planner import parse_intent
from executor import execute_plan
import config

# ─── Logging Setup ───────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("jarvis.log", encoding="utf-8"),
    ]
)
logger = logging.getLogger(__name__)

# ─── Graceful Shutdown ───────────────────────────────────────────────────────
_shutdown_requested = False

def _handle_signal(sig, frame):
    """Handle Ctrl+C and kill signals cleanly."""
    global _shutdown_requested
    _shutdown_requested = True
    stop_speaking()
    print("\n[JARVIS] Manual override received. Shutting down protocols.")

signal.signal(signal.SIGINT, _handle_signal)
signal.signal(signal.SIGTERM, _handle_signal)

# ─── Boot Sequence ───────────────────────────────────────────────────────────
BOOT_ART = """
╔══════════════════════════════════════════╗
║        J.A.R.V.I.S  SYSTEM  v2.0        ║
║   Just A Rather Very Intelligent System  ║
╚══════════════════════════════════════════╝
"""

EXIT_TRIGGERS = {"exit", "sleep", "shutdown", "goodbye", "bye jarvis"}

def _is_exit_command(text: str) -> bool:
    text_lower = text.lower()
    return any(trigger in text_lower for trigger in EXIT_TRIGGERS)

# ─── Main Loop ───────────────────────────────────────────────────────────────
def main():
    global _shutdown_requested

    print(BOOT_ART)
    logger.info("Initializing JARVIS systems...")

    init_db()
    logger.info("Memory database online.")

    llm = HybridLLM()
    logger.info(f"LLM loaded: {config.ONLINE_LLM_MODEL}")

    speak("JARVIS online. All systems nominal. How can I help?")
    logger.info("=== SYSTEMS ONLINE. AWAITING COMMAND ===")

    # Track JARVIS's state
    is_awake = False
    idle_counter = 0

    while not _shutdown_requested:
        try:
            # ── Step 1: Listen (Smart Mode) ─────────────────────────────────
            # Waits for wake word ONLY if he is currently asleep.
            user_input = listen(wait_for_wake=not is_awake)

            if not user_input or not user_input.strip():
                if is_awake:
                    idle_counter += 1
                    if idle_counter >= 2:  
                        speak("Going to standby. Call me if you need me.")
                        is_awake = False
                        idle_counter = 0
                continue

            # Command received, state is ACTIVE
            is_awake = True
            idle_counter = 0
            print(f"\n[USER] {user_input}")

            # ── Step 2: Check for exit or standby ───────────────────────────
            user_input_lower = user_input.lower()
            if _is_exit_command(user_input):
                speak("Shutting down all protocols.")
                logger.info("Exit command received.")
                break
                
            if "standby" in user_input_lower or "chup raho" in user_input_lower:
                speak("Standing by.")
                is_awake = False
                continue

            # ── Step 3: Save to memory ──────────────────────────────────────
            save_memory("user", user_input)
            context = get_recent_memory()

            # ── Step 4: Generate response ───────────────────────────────────
            logger.info("Generating response...")
            raw_response = llm.generate_response(user_input, context)

            # ── Step 5: Parse intent ────────────────────────────────────────
            plan_list = parse_intent(raw_response)

            # ── Step 6: Execute Sequence ────────────────────────────────────
            for task in plan_list:
                result = execute_plan(task)
                
                # ── Step 7: Save individual results to memory ───────────────
                memory_entry = f"action={task.get('action')} | {task.get('payload', '')} | result={result}"
                save_memory("assistant", memory_entry)

        except Exception as e:
            logger.critical(f"Unhandled error in main loop: {e}", exc_info=True)
            speak("I hit an unexpected error. But I don't lose — I adapt. Try again.")
            is_awake = False 

    logger.info("JARVIS shutdown complete.")
    print("\n[JARVIS] Goodbye.")

if __name__ == "__main__":
    main()