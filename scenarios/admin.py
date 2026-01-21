def evaluate_admin_scenarios(admin_contract: dict) -> dict:
    overview = admin_contract.get("agency_overview", {})

    return {
        "agency_at_risk": overview.get("managers_underperforming", 0) >= 2,
        "agency_thriving": overview.get("managers_with_momentum", 0) >= 2
    }
