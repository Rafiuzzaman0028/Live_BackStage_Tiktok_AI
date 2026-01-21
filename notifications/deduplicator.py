def is_duplicate(existing_notifications: list, message: str) -> bool:
    for n in existing_notifications:
        if (
            n.get("message") == message
            and n.get("status") == "active"
        ):
            return True
    return False
