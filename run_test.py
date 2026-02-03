import os
import json

OUTPUT_DIR = "data/processed/notifications"
os.makedirs(OUTPUT_DIR, exist_ok=True)


# CREATOR DAILY TEST


from analysis.builder import build_creator_contract
from ai.engine import run_creator_ai
from notifications.dispatcher import dispatch_creator_notification

SNAPSHOT_TIME = "2026-01-10T12:00:00Z"

# Load DAILY creator snapshot (month-to-date)
with open("data/raw/snapshots/creator.json", "r") as f:
    creator_snapshot = json.load(f)

# Build creator contracts
contracts = build_creator_contract(
    raw_snapshot=creator_snapshot,
    snapshot_time=SNAPSHOT_TIME
)

# TEST INJECTION: Close-to-M2 scenario



# MANAGER DAILY TEST


from analysis.manager_builder import build_manager_contract
from scenarios.manager import evaluate_manager_scenarios
from ai.manager_engine import run_manager_ai
from notifications.manager_dispatcher import dispatch_manager_notification

# Group creators by manager
manager_groups = {}
for c in contracts:
    manager = c["identity"]["manager_name"]
    manager_groups.setdefault(manager, []).append(c)

manager_contracts = []

for manager_name, creators in manager_groups.items():
    manager_contract = build_manager_contract(manager_name, creators)
    manager_contract["scenarios"] = evaluate_manager_scenarios(manager_contract)

    manager_ai = run_manager_ai(manager_contract)

    manager_notification = dispatch_manager_notification(
        manager_contract=manager_contract,
        ai_output=manager_ai,
        snapshot_time=SNAPSHOT_TIME
    )


    manager_contracts.append(manager_contract)


# ADMIN DAILY TEST


from analysis.admin_builder import build_admin_contract
from scenarios.admin import evaluate_admin_scenarios
from ai.admin_engine import run_admin_ai
from notifications.admin_dispatcher import dispatch_admin_notification

admin_contract = build_admin_contract(manager_contracts)
admin_contract["scenarios"] = evaluate_admin_scenarios(admin_contract)

admin_ai = run_admin_ai(admin_contract)

admin_notification = dispatch_admin_notification(
    admin_contract=admin_contract,
    ai_output=admin_ai,
    snapshot_time=SNAPSHOT_TIME
)

creator_daily_output = {
    "snapshot_time": SNAPSHOT_TIME,
    "creators": []
}

from scenarios.creator import evaluate_creator_scenarios

for contract in contracts:
    # 1. Evaluate scenarios for EVERY creator
    contract["scenarios"] = evaluate_creator_scenarios(contract)

    # 2. Run AI
    creator_ai = run_creator_ai(contract)

    # 3. Build embedded alert
    alert = dispatch_creator_notification(
        creator_contract=contract,
        ai_output=creator_ai,
        snapshot_time=SNAPSHOT_TIME
    ) or {"active": False}

    # 4. Aggregate
    creator_daily_output["creators"].append({
        "creator_id": contract["identity"]["creator_id"],
        "summary": creator_ai["summary"],
        "reason": creator_ai["reason"],
        "suggested_actions": creator_ai["suggested_actions"],
        "scenarios": contract["scenarios"],
        "alert": alert
    })


# Save aggregated creator file
with open("data/processed/notifications/creator.json", "w") as f:
    json.dump(creator_daily_output, f, indent=2)


# AGGREGATE MANAGER OUTPUT

manager_daily_output = {
    "snapshot_time": SNAPSHOT_TIME,
    "managers": []
}


for manager_contract in manager_contracts:
    manager_ai = run_manager_ai(manager_contract)

    alert = dispatch_manager_notification(
        manager_contract=manager_contract,
        ai_output=manager_ai,
        snapshot_time=SNAPSHOT_TIME
    ) or {"active": False}

    manager_daily_output["managers"].append({
        "manager_name": manager_contract["identity"]["manager_name"],
        "summary": manager_ai["summary"],
        "reason": manager_ai["reason"],
        "suggested_actions": manager_ai["suggested_actions"],
        "scenarios": manager_contract["scenarios"],
        "alert": alert
    })


with open("data/processed/notifications/manager.json", "w") as f:
    json.dump(manager_daily_output, f, indent=2)

# AGGREGATE ADMIN OUTPUT

admin_daily_output = {
    "snapshot_time": SNAPSHOT_TIME,
    "summary": admin_ai["summary"],
    "reason": admin_ai["reason"],
    "suggested_actions": admin_ai["suggested_actions"],
    "alert": admin_notification or {"active": False}
}

with open("data/processed/notifications/admin.json", "w") as f:
    json.dump(admin_daily_output, f, indent=2)


# WRITE AGGREGATED OUTPUT FILES

with open(os.path.join(OUTPUT_DIR, "creator.json"), "w") as f:
    json.dump(creator_daily_output, f, indent=2)

with open(os.path.join(OUTPUT_DIR, "manager.json"), "w") as f:
    json.dump(manager_daily_output, f, indent=2)

with open(os.path.join(OUTPUT_DIR, "admin.json"), "w") as f:
    json.dump(admin_daily_output, f, indent=2)

print("\n✅ Aggregated outputs written to data/processed/notifications/")
