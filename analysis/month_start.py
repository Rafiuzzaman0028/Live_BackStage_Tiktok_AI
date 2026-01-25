# Month-Start AI Logic
from typing import List, Dict
MILESTONES = {
    "M0.5": 75000,
    "M1": 150000,
    "M2": 500000
}


def assign_performance_milestone(monthly_diamonds: int) -> str:
    if monthly_diamonds >= MILESTONES["M2"]:
        return "M2"
    if monthly_diamonds >= MILESTONES["M1"]:
        return "M1"
    if monthly_diamonds >= MILESTONES["M0.5"]:
        return "M0.5"
    return "M0.5"


def apply_m1r(performance_milestone: str, historical_milestones: list) -> str:
    """
    Apply M1R only if M1 was achieved in two different months.
    """
    if performance_milestone == "M1" and "M1" in historical_milestones:
        return "M1R"
    return performance_milestone


def build_month_start_target(creator: dict) -> dict:
    performance = assign_performance_milestone(
        creator["monthly_diamonds"]
    )

    reward_status = apply_m1r(
        performance,
        creator.get("historical_milestones", [])
    )

    return {
        "creator_id": creator["creator_id"],
        "manager_id": creator["manager_id"],
        "performance_milestone": performance,
        "reward_status": reward_status,
        "target": {
            "milestone": performance,
            "diamonds": MILESTONES[performance]
        }
    }


# MAIN Month-Start Runner

def run_month_start_ai(
    previous_creators: list,
    previous_managers: list,
    snapshot_time: str
) -> dict:
    """
    Month-start AI:
    - Sets new targets for creators & managers
    - Generates welcome messages
    """

    creator_targets = []
    manager_targets = {}
    welcome_messages = []

    # CREATOR TARGETS
 
    for c in previous_creators:
        creator_input = {
            "creator_id": c["user"]["username"],
            "manager_id": c.get("manager"),
            "monthly_diamonds": c.get("diamonds", 0),
            "historical_milestones": c.get("achieved_milestones", [])
        }

        target = build_month_start_target(creator_input)
        creator_targets.append(target)

        historical = c.get("achieved_milestones", [])

        if historical:
            last_achieved = historical[-1]
            message = (
                f"Last month you achieved {last_achieved}. "
                f"Your new target for this month is {target['target']['diamonds']} diamonds."
            )
        else:
            message = (
                "Based on last month’s performance, your starting target "
                f"for this month is {target['target']['diamonds']} diamonds."
            )

        welcome_messages.append({
            "role": "creator",
            "id": target["creator_id"],
            "type": "month_start_target",
            "message": message
        })



        # Aggregate for manager
        manager_id = target["manager_id"]
        manager_targets.setdefault(manager_id, 0)
        manager_targets[manager_id] += target["target"]["diamonds"]
     
        
    # MANAGER TARGETS

    final_manager_targets = []

    for m in previous_managers:
        manager_id = m["id"]
        final_manager_targets.append({
            "manager_id": manager_id,
            "manager_username": m["user"]["username"],
            "team_target_diamonds": manager_targets.get(manager_id, 0)
        })

        welcome_messages.append({
            "role": "manager",
            "id": m["user"]["username"],
            "type": "month_start_team_target",
            "message": (
                "New month has started. Team targets have been set "
                "based on last month’s performance."
            )
        })

    welcome_messages.append({
        "role": "admin",
        "id": "admin",
        "type": "month_start_overview",
        "message": (
            "A new month has started. Creator and manager targets "
            "have been set based on last month’s performance."
        )
    })


    return {
        "creator_targets": {
            "snapshot_time": snapshot_time,
            "creators": creator_targets
        },
        "manager_targets": {
            "snapshot_time": snapshot_time,
            "managers": final_manager_targets
        },
        "welcome_messages": {
            "snapshot_time": snapshot_time,
            "messages": welcome_messages
        }
    }
