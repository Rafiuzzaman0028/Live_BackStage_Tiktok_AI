def build_admin_contract(manager_contracts: list[dict]) -> dict:
    total_managers = len(manager_contracts)

    team_underperforming = 0
    strong_team_momentum = 0

    for m in manager_contracts:
        scenarios = m.get("scenarios", {})
        if scenarios.get("team_underperforming"):
            team_underperforming += 1
        if scenarios.get("strong_team_momentum"):
            strong_team_momentum += 1

    return {
        "identity": {
            "role": "admin"
        },
        "agency_overview": {
            "total_managers": total_managers,
            "managers_underperforming": team_underperforming,
            "managers_with_momentum": strong_team_momentum
        },
        "managers": manager_contracts
    }
