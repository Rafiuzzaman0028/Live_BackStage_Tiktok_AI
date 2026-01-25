from typing import List, Dict
from scenarios.creator import evaluate_creator_scenarios


def build_creator_contract(
    raw_snapshot,
    snapshot_time: str,
    timezone: str = "UTC"
) -> List[Dict]:
    """
    Build Creator AI Data Contracts from backend creator.json

    Expected backend format:
    raw_snapshot = [
        {
            "id": int,
            "user": { "username": str },
            "manager": int,
            "manager_name": str,
            "diamonds": int,
            "live_duration": float,
            "valid_go_live_days": int,
            "estimated_bonus_contribution": float
        }
    ]
    """

    contracts = []

    # Backend always sends a LIST of creators
    if not isinstance(raw_snapshot, list):
        return contracts

    for c in raw_snapshot:
        username = c["user"]["username"]

        diamonds = c.get("diamonds", 0)
        live_hours = c.get("live_duration", 0.0)
        live_days = c.get("valid_go_live_days", 0)
        bonus_amount = c.get("estimated_bonus_contribution", 0.0)

        contract = {
            "meta": {
                "snapshot_time": snapshot_time,
                "timezone": timezone,
                "period": "monthly",
                "day_scope": "calendar_day"
            },

            "identity": {
                "creator_id": username,
                "creator_username": username,
                "manager_id": c.get("manager"),
                "manager_name": c.get("manager_name", "-"),

                # propagate milestone for daily metrics
                "performance_milestone": (
                    c.get("achieved_milestones")[-1]
                    if c.get("achieved_milestones")
                    else None
                )
            },

            "today_performance": {
                "coins_today": 0,
                "hours_today": 0.0
            },

            "current_month": {
                "coins_total": diamonds,
                "hours_total": live_hours,
                "valid_go_live_days": live_days,   
                "valid_days": live_days,         
                "diamonds_total": diamonds,
                "monetary_equivalent": bonus_amount
            },

            "targets": {
                "coins_target": None,
                "hours_target": None,
                "valid_days_target": None,
                "milestones": {
                    "M0_5": False,
                    "M1": False,
                    "M1R": False,
                    "M2": False
                }
            },

            "progress": {},

            "pace_analysis": {},

            "historical_comparison": {
                "last_month": {
                    "coins_total": 0,
                    "hours_total": 0,
                    "valid_days": 0
                },
                "delta_vs_last_month": {
                    "coins_pct": 0,
                    "hours_pct": 0,
                    "valid_days_pct": 0
                }
            },

            "rankings": {
                "rank_all_time": None,
                "rank_change": None
            },

            "scenarios": {},

            "alerts_context": {
                "active_alerts_count": 0,
                "last_alert_sent_at": None
            }
        }

        # Evaluate creator scenarios
        contract["scenarios"] = evaluate_creator_scenarios(contract)

        contracts.append(contract)

    return contracts
