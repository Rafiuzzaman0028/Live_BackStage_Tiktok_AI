from pathlib import Path
from ai.llm_client import run_llm

PROMPT_PATH = Path("ai/prompts/manager.md")

# 🔒 Safe toggle: backend / local can disable LLM anytime
USE_LLM = True


def load_prompt() -> str:
    return PROMPT_PATH.read_text(encoding="utf-8")


def run_manager_ai(manager_contract: dict) -> dict:
    """
    Generate AI interpretation for a manager contract.
    - Uses deterministic scenarios as source of truth
    - LLM is used ONLY for wording
    """

    scenarios = manager_contract.get("scenarios", {})

    # -------------------------------
    # ✅ CANONICAL FALLBACK RESPONSES
    # -------------------------------

    if scenarios.get("team_underperforming"):
        fallback = {
            "summary": "Several creators in your team are falling behind their targets.",
            "reason": "Multiple creators are currently off pace and may need attention.",
            "suggested_actions": [
                "Review underperforming creators individually",
                "Encourage consistent live schedules"
            ],
            "notification": {
                "send": True,
                "priority": "high",
                "message": "Your team has multiple creators behind target."
            }
        }

    elif scenarios.get("strong_team_momentum"):
        fallback = {
            "summary": "Your team is showing strong momentum.",
            "reason": "Multiple creators are close to reaching milestones.",
            "suggested_actions": [
                "Maintain current team strategies",
                "Support creators nearing milestones"
            ],
            "notification": {
                "send": False
            }
        }

    else:
        fallback = {
            "summary": "Your team performance is stable.",
            "reason": "No major risks or opportunities detected at this time.",
            "suggested_actions": [
                "Continue monitoring team performance"
            ],
            "notification": {
                "send": False
            }
        }

    # -------------------------------
    #  OPTIONAL LLM ENHANCEMENT
    # -------------------------------

    if not USE_LLM:
        return fallback

    prompt = load_prompt()

    llm_payload = {
        "scenarios": scenarios,
        "team_context": manager_contract,
        "fallback": fallback
    }

    return run_llm(
        system_prompt=prompt,
        user_payload=llm_payload,
        fallback=fallback
    )
