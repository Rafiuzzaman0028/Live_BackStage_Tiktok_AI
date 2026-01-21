import json
from pathlib import Path

STORE_PATH = Path("data/processed/notifications")
STORE_PATH.mkdir(parents=True, exist_ok=True)


def load_notifications(creator_id: str) -> list:
    file_path = STORE_PATH / f"{creator_id}.json"
    if not file_path.exists():
        return []
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_notification(creator_id: str, notification: dict):
    file_path = STORE_PATH / f"{creator_id}.json"

    notifications = load_notifications(creator_id)
    notifications.append(notification)

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(notifications, f, indent=2)
