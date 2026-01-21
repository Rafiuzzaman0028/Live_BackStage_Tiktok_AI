from pathlib import Path
from ai.llm_client import run_llm
from analysis.pace import calculate_required_hours_per_day


PROMPT_PATH = Path("ai/prompts/creator.md")

# 🔒 Safe toggle: backend / local can disable LLM anytime
USE_LLM = True


def load_prompt() -> str:
    return PROMPT_PATH.read_text(encoding="utf-8")


def run_creator_ai(contract: dict) -> dict:
    """
    Generate AI interpretation for a creator contract.
    - NEVER calculates numbers
    - Scenario logic remains authoritative
    - LLM is used ONLY for wording
    """

    scenarios = contract.get("scenarios", {})

    # -------------------------------
    # ✅ CANONICAL FALLBACK RESPONSES
    # -------------------------------

    if scenarios.get("behind_target"):
        fallback = {
            "summary": "You are currently behind your monthly target.",
            "reason": "Your current pace is below what is needed to reach the target within the remaining time.",
            "suggested_actions": [
                "Increase your live frequency over the next few days",
                "Focus on maintaining consistent session lengths"
            ],
            "notification": {
                "send": True,
                "priority": "high",
                "message": "You are falling behind your target. Increasing activity now can help you recover."
            }
        }

        # ✅ Close-to-M2 bonus opportunity
    elif scenarios.get("bonus_opportunity"):
        required_hours = calculate_required_hours_per_day(contract)

        if required_hours is not None and required_hours < 0.5:
            required_hours = None
            
        actions = [
            "Maintain consistent active days for the rest of the month"
        ]

        if required_hours is not None:
            actions.insert(
                0,
                f"Go live approximately {required_hours} hours per day to reach M2 this month"
            )

        fallback = {
            "summary": "You are very close to achieving your M2 target.",
            "reason": (
                "Your current performance puts you within reach of M2. "
                "Reaching it this month will unlock an additional 25,000 diamonds bonus."
            ),
            "suggested_actions": actions,
            "notification": {
                "send": True,
                "priority": "high",
                "message": (
                    "You are close to M2. Reach it this month to earn a 25,000 diamonds bonus."
                )
            }
        }

    elif scenarios.get("milestone_near"):
        fallback = {
            "summary": "You are very close to reaching your next milestone.",
            "reason": "Your recent performance has kept you near the milestone threshold.",
            "suggested_actions": [
                "Maintain your current momentum",
                "Focus on completing your next sessions consistently"
            ],
            "notification": {
                "send": True,
                "priority": "high",
                "message": "You are close to your next milestone. Keep this pace to reach it soon."
            }
        }
    else:
        fallback = {
            "summary": "Your performance is currently stable.",
            "reason": "No major performance risks or target issues are detected at this time.",
            "suggested_actions": [
                "Maintain your current routine",
                "Continue focusing on consistency"
                ],
            "notification": {
                "send": False
            }
        }

    # -------------------------------
    # 🤖 OPTIONAL LLM ENHANCEMENT
    # -------------------------------

    if not USE_LLM:
        return fallback

    prompt = load_prompt()

    llm_payload = {
        "scenarios": scenarios,
        "progress": contract.get("progress"),
        "pace_analysis": contract.get("pace_analysis"),
        "historical_comparison": contract.get("historical_comparison"),
        "fallback": fallback
    }

    return run_llm(
        system_prompt=prompt,
        user_payload=llm_payload,
        fallback=fallback
    )
