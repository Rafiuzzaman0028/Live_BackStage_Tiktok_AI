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

# Month-start import
from analysis.month_start import run_month_start_ai

app = FastAPI(title="AI Performance System v1.0")


# ============================
# REQUEST MODELS
# ============================

class DailyRequest(BaseModel):
    snapshot_time: str
    creators: List[Dict[str, Any]]
    managers: List[Dict[str, Any]]


class MonthStartRequest(BaseModel):
    snapshot_time: str
    previous_creators: List[Dict[str, Any]]
    previous_managers: List[Dict[str, Any]]


# ============================
# DAILY AI ENDPOINT
# ============================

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

        creator_output["creators"].append({
            "creator_id": contract["identity"]["creator_id"],
            "summary": ai_out["summary"],
            "reason": ai_out["reason"],
            "suggested_actions": ai_out["suggested_actions"],
            "scenarios": contract["scenarios"],
            "alert": alert
        })

    # Manager aggregation
    manager_groups = {}
    for c in creator_contracts:
        manager_groups.setdefault(
            c["identity"]["manager_name"], []
        ).append(c)

    manager_contracts = []
    manager_output = {
        "snapshot_time": SNAPSHOT_TIME,
        "managers": []
    }

    for manager_name, creators in manager_groups.items():
        m_contract = build_manager_contract(manager_name, creators)
        m_contract["scenarios"] = evaluate_manager_scenarios(m_contract)
        m_ai = run_manager_ai(m_contract)

        alert = dispatch_manager_notification(
            manager_contract=m_contract,
            ai_output=m_ai,
            snapshot_time=SNAPSHOT_TIME
        ) or {"active": False}

        manager_output["managers"].append({
            "manager_name": manager_name,
            "summary": m_ai["summary"],
            "reason": m_ai["reason"],
            "suggested_actions": m_ai["suggested_actions"],
            "scenarios": m_contract["scenarios"],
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

    admin_output = {
        "snapshot_time": SNAPSHOT_TIME,
        "summary": admin_ai["summary"],
        "reason": admin_ai["reason"],
        "suggested_actions": admin_ai["suggested_actions"],
        "alert": admin_alert
    }

    return {
        "creator": creator_output,
        "manager": manager_output,
        "admin": admin_output
    }


# ============================
# MONTH-START AI ENDPOINT
# ============================

@app.post("/v1/month-start/run")
def run_month_start(payload: MonthStartRequest):
    return run_month_start_ai(
        previous_creators=payload.previous_creators,
        previous_managers=payload.previous_managers,
        snapshot_time=payload.snapshot_time
    )
