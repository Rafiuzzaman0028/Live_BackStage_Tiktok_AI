def evaluate_manager_scenarios(manager_contract: dict) -> dict:
    risks = manager_contract.get("risk_summary", {})

    return {
        # Earlier visibility into team problems
        "team_underperforming": risks.get("behind_target", 0) >= 2,

        # Catch inactivity before it spreads
        "multiple_inactive_creators": risks.get("low_activity_risk", 0) >= 2,

        # Recognize momentum as soon as it appears
        "strong_team_momentum": risks.get("milestone_near", 0) >= 1
    }
