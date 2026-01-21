def dispatch_creator_notification(
    creator_contract: dict,
    ai_output: dict,
    snapshot_time: str
):
    """
    Create and store a notification if AI says so.
    Returns notification dict or None.
    """
    notif = ai_output.get("notification", {})
    if not notif.get("send"):
        return None

    return {
        "creator_id": creator_contract["identity"]["creator_id"],
        "type": "performance_alert",
        "priority": notif.get("priority", "low"),
        "message": notif.get("message"),
        "created_at": snapshot_time,
        "expires_at": snapshot_time[:7] + "-31T23:59:59Z",
        "status": "active"
    }


