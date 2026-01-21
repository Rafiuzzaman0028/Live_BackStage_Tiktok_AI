def dispatch_manager_notification(
    manager_contract: dict,
    ai_output: dict,
    snapshot_time: str
):
    notif = ai_output.get("notification", {})
    if not notif.get("send"):
        return None

    return {
        "manager_name": manager_contract["identity"]["manager_name"],
        "type": "team_alert",
        "priority": notif.get("priority", "low"),
        "message": notif.get("message"),
        "created_at": snapshot_time,
        "status": "active"
    }
