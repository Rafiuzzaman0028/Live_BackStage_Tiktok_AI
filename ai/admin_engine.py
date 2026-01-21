from pathlib import Path
from ai.llm_client import run_llm

PROMPT_PATH = Path("ai/prompts/admin.md")

# 🔒 Safe toggle: backend / local can disable LLM anytime
USE_LLM = True


def load_prompt() -> str:
    return PROMPT_PATH.read_text(encoding="utf-8")


def run_admin_ai(admin_contract: dict) -> dict:
    """
    Generate AI interpretation for an admin contract.
    - Scenarios are authoritative
    - LLM is used ONLY for wording
    """

    scenarios = admin_contract.get("scenarios", {})

    # -------------------------------
    # ✅ CANONICAL FALLBACK RESPONSES
    # -------------------------------

    if scenarios.get("agency_at_risk"):
        fallback = {
            "summary": "Multiple teams in your agency are underperforming.",
            "reason": "Several managers currently have multiple creators falling behind target.",
            "suggested_actions": [
                "Review manager performance today",
                "Reallocate attention to struggling teams"
            ],
            "notification": {
                "send": True,
                "priority": "high",
                "message": "Your agency has multiple underperforming teams."
            }
        }

    elif scenarios.get("agency_thriving"):
        fallback = {
            "summary": "Your agency is showing strong overall performance.",
            "reason": "Several teams are maintaining strong momentum.",
            "suggested_actions": [
                "Maintain current strategies",
                "Recognize strong-performing managers"
            ],
            "notification": {
                "send": False
            }
        }

    else:
        fallback = {
            "summary": "Your agency performance is stable.",
            "reason": "No major risks or opportunities detected across teams.",
            "suggested_actions": [
                "Continue monitoring agency performance"
            ],
            "notification": {
                "send": False
            }
        }

  
    #  OPTIONAL LLM ENHANCEMENT

    if not USE_LLM:
        return fallback

    prompt = load_prompt()

    llm_payload = {
        "scenarios": scenarios,
        "agency_context": admin_contract,
        "fallback": fallback
    }

    return run_llm(
        system_prompt=prompt,
        user_payload=llm_payload,
        fallback=fallback
    )
