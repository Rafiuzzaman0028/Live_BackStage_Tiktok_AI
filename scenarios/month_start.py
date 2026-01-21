#scenarios/month_start.py
# scenario flags only

def build_month_start_scenarios(result: dict) -> dict:
    return {
        "month_start": True,
        "consistency_reward": result["reward_status"] == "M1R",
        "milestone_upgraded": False,   # future-proofed
        "recovery_month": result["performance_milestone"] == "M0.5"
    }
