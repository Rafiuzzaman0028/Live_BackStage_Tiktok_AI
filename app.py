from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Dict, Any

# Daily imports
from analysis.builder import build_creator_contract
from analysis.manager_builder import build_manager_contract
from analysis.admin_builder import build_admin_contract
from scenarios.creator import evaluate_creator_scenarios
from scenarios.manager import evaluate_manager_scenarios
from scenarios.admin import evaluate_admin_scenarios
from ai.engine import run_creator_ai
from ai.manager_engine import run_manager_ai
from ai.admin_engine import run_admin_ai
from notifications.dispatcher import dispatch_creator_notification
from notifications.manager_dispatcher import dispatch_manager_notification
from notifications.admin_dispatcher import dispatch_admin_notification
from datetime import datetime, timezone
import calendar

# Month-start import
from analysis.month_start import run_month_start_ai

app = FastAPI(title="AI Performance System v1.0")

def build_creator_message(contract, metrics):
    scenarios = contract.get("scenarios", {})
    gap = metrics.get("gap_percent", 0)
    activity_ratio = metrics.get("activity_days_ratio", 0)

    # --- HIGH PERFORMANCE ---
    if gap > 10:
        summary = f"Strong momentum — you're {gap:.1f}% ahead of pace."
        reason = (
            "Your consistency this month is paying off. "
            "Maintaining this rhythm keeps you comfortably on track."
        )
        actions = [
            "Keep your current live schedule",
            "Maintain session length and engagement"
        ]

    # --- SLIGHTLY BEHIND BUT ACTIVE ---
    elif gap >= -10 and not scenarios.get("low_activity_risk"):
        summary = f"You're only {abs(gap):.1f}% behind pace."
        reason = (
            "Your activity level is solid, and a small increase "
            "can quickly bring you back on track."
        )
        actions = [
            "Add 1–2 extra live sessions this week",
            "Focus on peak engagement hours"
        ]

    # --- CLEAR RISK ---
    elif scenarios.get("behind_target"):
        summary = f"You're currently {abs(gap):.1f}% behind expected progress."
        reason = (
            "Low activity is the main factor affecting your performance right now."
        )
        actions = [
            "Increase live days this week",
            "Extend average session duration"
        ]

    # --- LOW ACTIVITY WARNING ---
    elif scenarios.get("low_activity_risk"):
        summary = "Your activity level is lower than expected."
        reason = (
            "Staying consistent with live days is essential "
            "to remain competitive throughout the month."
        )
        actions = [
            "Set a minimum live-day target",
            "Create a fixed streaming schedule"
        ]

    # --- DEFAULT / STABLE ---
    else:
        summary = "You're progressing steadily this month."
        reason = (
            "Continue building consistency to strengthen your results over time."
        )
        actions = [
            "Maintain regular live sessions",
            "Track daily performance trends"
        ]

    # --- BONUS / M2 PUSH (OVERLAY) ---
    if scenarios.get("close_to_M2") or scenarios.get("bonus_opportunity"):
        reason += " You're close to the next milestone."
        actions.append(
            "Push slightly harder now to unlock the 25,000 diamond incentive"
        )

    return {
        "summary": summary,
        "reason": reason,
        "suggested_actions": actions
    }

def build_manager_message(manager, metrics):
    behind_ratio = metrics.get("creators_behind_ratio", 0)
    inactive_ratio = metrics.get("inactive_creators_ratio", 0)
    team_progress = metrics.get("team_target_progress_percent", 0)

    # --- HEALTHY TEAM ---
    if behind_ratio == 0:
        summary = "Your team is performing steadily."
        reason = (
            "All creators are currently on track, with no immediate risk signals."
        )
        actions = [
            "Maintain regular check-ins",
            "Reinforce current best practices"
        ]

    # --- MODERATE RISK ---
    elif behind_ratio <= 0.5:
        summary = f"{int(behind_ratio * 100)}% of your team is behind target."
        reason = (
            "Some creators are slipping, mainly due to reduced activity levels."
        )
        actions = [
            "Follow up with inactive creators",
            "Encourage consistent live schedules"
        ]

    # --- HIGH RISK ---
    else:
        summary = f"{int(behind_ratio * 100)}% of your team is currently at risk."
        reason = (
            "Low activity across multiple creators is impacting overall performance."
        )
        actions = [
            "Prioritize outreach to inactive creators",
            "Set short-term activity goals for the team"
        ]

    # --- ACTIVITY OVERLAY ---
    if inactive_ratio >= 0.5:
        reason += " Inactivity is the dominant risk factor right now."

    # --- POSITIVE OVERLAY ---
    if team_progress >= 100:
        reason += " Despite some risks, your team is meeting overall targets."

    return {
        "summary": summary,
        "reason": reason,
        "suggested_actions": actions
    }

def build_admin_message(metrics):
    creators_risk = metrics.get("creators_at_risk_ratio", 0)
    managers_risk = metrics.get("managers_at_risk_ratio", 0)

    # --- LOW RISK ---
    if creators_risk < 0.2:
        summary = "Agency performance is stable."
        reason = (
            "Most creators and managers are operating within healthy performance ranges."
        )
        actions = [
            "Continue monitoring daily performance",
            "Maintain current incentive and activity structures"
        ]

    # --- MODERATE RISK ---
    elif creators_risk < 0.5:
        summary = f"{int(creators_risk * 100)}% of creators are currently at risk."
        reason = (
            "Risk is emerging across some teams, primarily driven by reduced activity."
        )
        actions = [
            "Review manager-level follow-ups",
            "Reinforce minimum activity expectations"
        ]

    # --- HIGH RISK ---
    else:
        summary = f"{int(creators_risk * 100)}% of creators are currently at risk."
        reason = (
            "Low activity is the dominant risk factor affecting agency-wide performance."
        )
        actions = [
            "Trigger manager intervention workflows",
            "Review activity incentives and enforcement"
        ]

    # --- MANAGER OVERLAY ---
    if managers_risk > 0:
        reason += " Some managers may require additional oversight."

    return {
        "summary": summary,
        "reason": reason,
        "suggested_actions": actions
    }


# REQUEST MODELS


class DailyRequest(BaseModel):
    snapshot_time: str
    creators: List[Dict[str, Any]]
    managers: List[Dict[str, Any]]


class MonthStartRequest(BaseModel):
    snapshot_time: str
    previous_creators: List[Dict[str, Any]]
    previous_managers: List[Dict[str, Any]]

# DAILY AI ENDPOINT


@app.post("/v1/daily/run")
def run_daily_ai(payload: DailyRequest):
    SNAPSHOT_TIME = payload.snapshot_time

    # Build creator contracts
    creator_contracts = build_creator_contract(
        raw_snapshot=payload.creators,
        snapshot_time=SNAPSHOT_TIME
    )

    creator_output = {
        "snapshot_time": SNAPSHOT_TIME,
        "creators": []
    }

    for contract in creator_contracts:
        contract["scenarios"] = evaluate_creator_scenarios(contract)
        ai_out = run_creator_ai(contract)

        alert = dispatch_creator_notification(
            creator_contract=contract,
            ai_output=ai_out,
            snapshot_time=SNAPSHOT_TIME
        ) or {"active": False}


        # CREATOR METRICS (v1.1.2)
      
        try:
            snapshot_date = datetime.fromisoformat(
                SNAPSHOT_TIME.replace("Z", "")
                )
        except Exception:
            snapshot_date = datetime.now(timezone.utc)      
        day_of_month = snapshot_date.day
        total_days_in_month = calendar.monthrange(
            snapshot_date.year, snapshot_date.month
        )[1]

        # Canonical DAILY monthly target resolution

        scenarios = contract.get("scenarios", {})
        milestone = contract.get("identity", {}).get("performance_milestone")

        if scenarios.get("close_to_M2"):
            monthly_target = 500000
        elif milestone == "M2":
            monthly_target = 500000
        elif milestone == "M1":
            monthly_target = 150000
        elif milestone == "M0.5":
            monthly_target = 75000
        else:
            monthly_target = 150000


        current_diamonds = (
            contract.get("current_month", {}).get("diamonds_total")
            or 0
        )

        target_progress_percent = (
            (current_diamonds / monthly_target) * 100
            if monthly_target > 0 else 0
        )

        expected_progress_percent = (
            (day_of_month / total_days_in_month) * 100
        )

        gap_percent = target_progress_percent - expected_progress_percent

        # targets = contract.get("targets", {})

        # min_live_days = (
        #     targets.get("min_live_days")
        #     or targets.get("required_live_days")
        #     or targets.get("min_days")
        #     or 0
        # )

        # expected_live_days_by_today = (
        #     (day_of_month / total_days_in_month) * min_live_days
        # )

        # valid_go_live_days = (
        #     contract.get("activity", {}).get("valid_go_live_days")
        #     or contract.get("valid_go_live_days")
        #     or 0
        # )

        # activity_days_ratio = (
        #     valid_go_live_days / expected_live_days_by_today
        #     if expected_live_days_by_today > 0 else 0
        # )


        targets = contract.get("targets", {})

        min_live_days = (
            targets.get("min_live_days")
            or targets.get("required_live_days")
            or targets.get("min_days")
        )

        valid_go_live_days = (
            contract.get("current_month", {}).get("valid_go_live_days")
            or contract.get("activity", {}).get("valid_go_live_days")
            or contract.get("valid_go_live_days")
            or 0
        )

        # Expected live days so far (fallback-safe)
        if min_live_days:
            expected_live_days_by_today = (
                (day_of_month / total_days_in_month) * min_live_days
            )
        else:
            # Canonical fallback: 60% activity expectation
            expected_live_days_by_today = max(1, round(day_of_month * 0.6))

        activity_days_ratio = round(
            valid_go_live_days / expected_live_days_by_today, 2
        )


        creator_msg = build_creator_message(
            contract,
            {
                "gap_percent": gap_percent,
                "activity_days_ratio": activity_days_ratio
            }
        )


        creator_output["creators"].append({
            "creator_id": contract["identity"]["creator_id"],
            "summary": creator_msg["summary"],
            "reason": creator_msg["reason"],
            "suggested_actions": creator_msg["suggested_actions"],
            "scenarios": contract["scenarios"],
            "metrics": {
                "target_progress_percent": round(target_progress_percent, 1),
                "expected_progress_percent": round(expected_progress_percent, 1),
                "gap_percent": round(gap_percent, 1),
                "activity_days_ratio": round(activity_days_ratio, 2)
            },
            "alert": alert
        })


    manager_lookup = {
        m["id"]: m["user"].get("username")
        for m in payload.managers
    }

    manager_groups = {}

    for c in creator_contracts:
        #manager_id = c["identity"]["manager_id"]

        # manager_id fallback resolution
        manager_id = (
            c["identity"].get("manager_id")
            or c["identity"].get("manager")
            or c.get("manager")
        )

        if manager_id is None:
            raise ValueError(
                f"Missing manager_id for creator {c['identity'].get('creator_id')}"
            )


        manager_groups.setdefault(manager_id, {
            "manager_name": manager_lookup.get(manager_id, "unknown"),
            "creators": []
        })["creators"].append(c)


    manager_contracts = []
    manager_output = {
        "snapshot_time": SNAPSHOT_TIME,
        "managers": []
    }

    for manager_id, group in manager_groups.items():
        m_contract = build_manager_contract(
            group["manager_name"],
            group["creators"]
        )

        # Inject manager_id AFTER building the contract (safe)
        m_contract["identity"]["manager_id"] = manager_id
        m_contract["scenarios"] = evaluate_manager_scenarios(m_contract)
        # -----------------------------
        # MANAGER METRICS (v1.1.2)
        # -----------------------------
        total_creators = len(group["creators"])

        creators_behind = sum(
            1 for c in group["creators"]
            if c["scenarios"].get("behind_target")
        )

        low_activity = sum(
            1 for c in group["creators"]
            if c["scenarios"].get("low_activity_risk")
        )

        team_diamonds = sum(
            (
                c.get("performance", {}).get("diamonds")
                or c.get("stats", {}).get("diamonds")
                or c.get("diamonds")
                or 0
            )
            for c in group["creators"]
        )

        team_targets = sum(
            500000 if c["scenarios"].get("close_to_M2") else
            75000 if c["scenarios"].get("behind_target") else
            150000
            for c in group["creators"]
        )

        team_target_progress_percent = (
            (team_diamonds / team_targets) * 100
            if team_targets > 0 else 0
        )

        m_ai = run_manager_ai(m_contract)

        alert = dispatch_manager_notification(
            manager_contract=m_contract,
            ai_output=m_ai,
            snapshot_time=SNAPSHOT_TIME
        ) or {"active": False}

        manager_msg = build_manager_message(
            m_contract,
            {
                "creators_behind_ratio": round(
                    creators_behind / total_creators, 2
                ) if total_creators > 0 else 0,
                "inactive_creators_ratio": round(
                    low_activity / total_creators, 2
                ) if total_creators > 0 else 0,
                "team_target_progress_percent": round(team_target_progress_percent, 1)
            }
        )


        manager_output["managers"].append({
            "manager_id": manager_id,
            "manager_name": group["manager_name"],
            "summary": manager_msg["summary"],
            "reason": manager_msg["reason"],
            "suggested_actions": manager_msg["suggested_actions"],
            "scenarios": m_contract["scenarios"],
            "metrics": {
                "creators_behind_ratio": round(
                    creators_behind / total_creators, 2
                ) if total_creators > 0 else 0,
                "inactive_creators_ratio": round(
                    low_activity / total_creators, 2
                ) if total_creators > 0 else 0,
                "team_target_progress_percent": round(team_target_progress_percent, 1)
            },
            "alert": alert
        })



        manager_contracts.append(m_contract)

    # Admin
    admin_contract = build_admin_contract(manager_contracts)
    admin_contract["scenarios"] = evaluate_admin_scenarios(admin_contract)
    admin_ai = run_admin_ai(admin_contract)

    admin_alert = dispatch_admin_notification(
        admin_contract=admin_contract,
        ai_output=admin_ai,
        snapshot_time=SNAPSHOT_TIME
    ) or {"active": False}


    # ADMIN METRICS (v1.1.2)

    total_creators = sum(
        len(g["creators"]) for g in manager_groups.values()
    )

    creators_at_risk = sum(
        1 for g in manager_groups.values()
        for c in g["creators"]
        if c["scenarios"].get("behind_target")
    )

    managers_at_risk = sum(
        1 for m in manager_contracts
        if m["scenarios"].get("team_underperforming")
    )

    admin_msg = build_admin_message({
        "creators_at_risk_ratio": round(
            creators_at_risk / total_creators, 2
        ) if total_creators > 0 else 0,
        "managers_at_risk_ratio": round(
            managers_at_risk / len(manager_contracts), 2
        ) if manager_contracts else 0
    })


    admin_output = {
        "snapshot_time": SNAPSHOT_TIME,
        "summary": admin_msg["summary"],
        "reason": admin_msg["reason"],
        "suggested_actions": admin_msg["suggested_actions"],
        "metrics": {
            "creators_at_risk_ratio": round(
                creators_at_risk / total_creators, 2
            ) if total_creators > 0 else 0,
            "managers_at_risk_ratio": round(
                managers_at_risk / len(manager_contracts), 2
            ) if manager_contracts else 0
        },
        "alert": {
            "active": (
                creators_at_risk / total_creators >= 0.5
                if total_creators > 0 else False
            )
        }
    }


    return {
        "creator": creator_output,
        "manager": manager_output,
        "admin": admin_output
    }

# MONTH-START AI ENDPOINT

@app.post("/v1/month-start/run")
def run_month_start(payload: MonthStartRequest):
    return run_month_start_ai(
        previous_creators=payload.previous_creators,
        previous_managers=payload.previous_managers,
        snapshot_time=payload.snapshot_time
    )
