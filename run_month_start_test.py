import json
import os
from analysis.month_start import run_month_start_ai

SNAPSHOT_TIME = "2026-01-01T00:00:00Z"

INPUT_DIR = "data/raw/previous_month"
OUTPUT_DIR = "data/processed/month_start"

os.makedirs(OUTPUT_DIR, exist_ok=True)

# -------------------------------
# LOAD INPUTS
# -------------------------------
with open(f"{INPUT_DIR}/creator.json", "r") as f:
    previous_creators = json.load(f)

with open(f"{INPUT_DIR}/manager.json", "r") as f:
    previous_managers = json.load(f)

# -------------------------------
# RUN MONTH-START AI (CANONICAL)
# -------------------------------
month_start_output = run_month_start_ai(
    previous_creators=previous_creators,
    previous_managers=previous_managers,
    snapshot_time=SNAPSHOT_TIME
)

# -------------------------------
# WRITE OUTPUTS (ONLY PLACE THAT WRITES FILES)
# -------------------------------
with open(f"{OUTPUT_DIR}/creator_targets.json", "w") as f:
    json.dump(month_start_output["creator_targets"], f, indent=2)

with open(f"{OUTPUT_DIR}/manager_targets.json", "w") as f:
    json.dump(month_start_output["manager_targets"], f, indent=2)

with open(f"{OUTPUT_DIR}/welcome_messages.json", "w") as f:
    json.dump(month_start_output["welcome_messages"], f, indent=2)

print("✅ Month-start outputs written to data/processed/month_start/")
