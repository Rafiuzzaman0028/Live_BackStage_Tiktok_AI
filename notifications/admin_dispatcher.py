def dispatch_admin_notification(
    admin_contract: dict,
    ai_output: dict,
    snapshot_time: str
):
    notif = ai_output.get("notification", {})
    if not notif.get("send"):
        return None

    return {
        "role": "admin",
        "type": "agency_alert",
        "priority": notif.get("priority", "low"),
        "message": notif.get("message"),
        "created_at": snapshot_time,
        "status": "active"
    }
