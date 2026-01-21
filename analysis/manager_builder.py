def build_manager_contract(
    manager_name: str,
    creator_contracts: list[dict]
) -> dict:
    total_creators = len(creator_contracts)

    total_coins = sum(
        c["current_month"]["coins_total"]
        for c in creator_contracts
    )

    total_hours = sum(
        c["current_month"]["hours_total"]
        for c in creator_contracts
    )

    scenario_counts = {
        "behind_target": 0,
        "low_activity_risk": 0,
        "milestone_near": 0
    }

    for c in creator_contracts:
        scenarios = c.get("scenarios", {})
        for key in scenario_counts:
            if scenarios.get(key):
                scenario_counts[key] += 1

    return {
        "identity": {
            "manager_name": manager_name
        },
        "team_overview": {
            "total_creators": total_creators,
            "total_coins": total_coins,
            "total_hours": total_hours
        },
        "risk_summary": scenario_counts,
        "creators": creator_contracts
    }
