import os
import json

OUTPUT_DIR = "data/processed/notifications"
os.makedirs(OUTPUT_DIR, exist_ok=True)


# ===============================
# CREATOR DAILY TEST
# ===============================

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

# # ===============================
# # 🔧 TEST INJECTION: Close-to-M2 scenario
# # ===============================

# # contracts[0]["current_month"]["diamonds_total"] = 440_000   # 88% of M2
# # contracts[0]["targets"]["coins_target"] = 500_000

# # contracts[0]["progress"] = {
# #     "coins_progress_pct": 88.0
# # }

# # contracts[0]["pace_analysis"] = {
# #     "on_track_for_target": True
# # }

# # ===============================
# # 🔧 TEST INJECTION: Close-to-M2 scenario
# # ===============================

# for contract in contracts:
#     if contract["identity"]["creator_id"] == "creator_close_M2":
#         contract["current_month"]["diamonds_total"] = 440_000

# contracts[0]["targets"]["coins_target"] = 500_000

# contracts[0]["progress"] = {
#     "coins_progress_pct": 88
# }

# contracts[0]["pace_analysis"] = {
#     "on_track_for_target": True
# }

# # 🔁 IMPORTANT: re-run scenario evaluation AFTER injection
# from scenarios.creator import evaluate_creator_scenarios
# contracts[0]["scenarios"] = evaluate_creator_scenarios(contracts[0])



# Run Creator AI for first creator
# creator_ai = run_creator_ai(contracts[0])

# creator_notification = dispatch_creator_notification(
#     creator_contract=contracts[0],
#     ai_output=creator_ai,
#     snapshot_time=SNAPSHOT_TIME
# )

# print("\n=== Creator Notification Result ===")
# print(creator_notification)

# print("\n=== Creator AI Output ===")
# print(json.dumps(creator_ai, indent=2))

# print("\nCreators processed:", len(contracts))
# print("\nFirst creator contract:")
# print(json.dumps(contracts[0], indent=2))
# print("\nCreator scenarios:")
# print(contracts[0]["scenarios"])


# ===============================
# MANAGER DAILY TEST
# ===============================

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

    # print(f"\n=== Manager ({manager_name}) Notification ===")
    # print(manager_notification)

    # print("\n=== Manager AI Output ===")
    # print(json.dumps(manager_ai, indent=2))

    manager_contracts.append(manager_contract)


# ===============================
# ADMIN DAILY TEST
# ===============================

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

# print("\n=== Admin Notification Result ===")
# print(admin_notification)

# print("\n=== Admin AI Output ===")
# print(json.dumps(admin_ai, indent=2))

# ===============================
# AGGREGATE CREATOR OUTPUT
# ===============================

# creator_daily_output = {
#     "snapshot_time": SNAPSHOT_TIME,
#     "creators": [],
#     "alerts": []
# }

creator_daily_output = {
    "snapshot_time": SNAPSHOT_TIME,
    "creators": []
}

# for contract in contracts:
#     creator_ai = run_creator_ai(contract)

#     notification = dispatch_creator_notification(
#         creator_contract=contract,
#         ai_output=creator_ai,
#         snapshot_time=SNAPSHOT_TIME
#     )

#     creator_daily_output["creators"].append({
#         "creator_id": contract["identity"]["creator_id"],
#         "summary": creator_ai["summary"],
#         "reason": creator_ai["reason"],
#         "suggested_actions": creator_ai["suggested_actions"],
#         "scenarios": contract["scenarios"]
#     })

#     if notification:
#         creator_daily_output["alerts"].append(notification)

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

# ===============================
# AGGREGATE MANAGER OUTPUT
# ===============================

# manager_daily_output = {
#     "snapshot_time": SNAPSHOT_TIME,
#     "managers": [],
#     "alerts": []
# }

manager_daily_output = {
    "snapshot_time": SNAPSHOT_TIME,
    "managers": []
}


for manager_contract in manager_contracts:
    manager_ai = run_manager_ai(manager_contract)

    # notification = dispatch_manager_notification(
    #     manager_contract=manager_contract,
    #     ai_output=manager_ai,
    #     snapshot_time=SNAPSHOT_TIME
    # )

#     manager_daily_output["managers"].append({
# #        "manager_id": manager_contract["identity"]["manager_id"],
#         "manager_name": manager_contract["identity"]["manager_name"],

#         "manager_name": manager_contract["identity"]["manager_name"],
#         "summary": manager_ai["summary"],
#         "reason": manager_ai["reason"],
#         "team_insight": manager_ai.get("team_insight", {}),
#         "scenarios": manager_contract["scenarios"]
#     })

    # manager_daily_output["managers"].append({
    #     "manager_name": manager_contract["identity"]["manager_name"],
    #     "summary": manager_ai["summary"],
    #     "reason": manager_ai["reason"],
    #     "suggested_actions": manager_ai["suggested_actions"],
    #     "scenarios": manager_contract["scenarios"]
    # })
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


    # if notification:
    #     manager_daily_output["alerts"].append(notification)

with open("data/processed/notifications/manager.json", "w") as f:
    json.dump(manager_daily_output, f, indent=2)

# ===============================
# AGGREGATE ADMIN OUTPUT
# ===============================

# admin_daily_output = {
#     "snapshot_time": SNAPSHOT_TIME,
#     "summary": admin_ai["summary"],
#     "reason": admin_ai["reason"],
#     "suggested_actions": admin_ai["suggested_actions"],
#     "alerts": []
# }

# if admin_notification:
#     admin_daily_output["alerts"].append(admin_notification)
admin_daily_output = {
    "snapshot_time": SNAPSHOT_TIME,
    "summary": admin_ai["summary"],
    "reason": admin_ai["reason"],
    "suggested_actions": admin_ai["suggested_actions"],
    "alert": admin_notification or {"active": False}
}

with open("data/processed/notifications/admin.json", "w") as f:
    json.dump(admin_daily_output, f, indent=2)

# ===============================
# WRITE AGGREGATED OUTPUT FILES
# ===============================

with open(os.path.join(OUTPUT_DIR, "creator.json"), "w") as f:
    json.dump(creator_daily_output, f, indent=2)

with open(os.path.join(OUTPUT_DIR, "manager.json"), "w") as f:
    json.dump(manager_daily_output, f, indent=2)

with open(os.path.join(OUTPUT_DIR, "admin.json"), "w") as f:
    json.dump(admin_daily_output, f, indent=2)

print("\n✅ Aggregated outputs written to data/processed/notifications/")
