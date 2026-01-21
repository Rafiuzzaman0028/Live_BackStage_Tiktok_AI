#analysis/pace.py
import calendar
from datetime import datetime


def calculate_pace(
    diamonds_earned: int,
    diamonds_target: int,
    current_day: int
) -> dict:
    """
    Calculate required pace and on-track status.
    """

    now = datetime.utcnow()
    days_in_month = calendar.monthrange(now.year, now.month)[1]
    days_remaining = max(days_in_month - current_day, 0)

    remaining = max(diamonds_target - diamonds_earned, 0)

    required_daily = (
        remaining / days_remaining
        if days_remaining > 0 else remaining
    )

    current_daily_avg = (
        diamonds_earned / current_day
        if current_day > 0 else 0
    )

    return {
        "required_daily_coins": round(required_daily),
        "required_daily_hours": None,
        "current_daily_coins_avg": round(current_daily_avg),
        "current_daily_hours_avg": None,
        "on_track_for_target": current_daily_avg >= required_daily
    }
def calculate_required_hours_per_day(contract: dict) -> float | None:
    """
    Calculate how many live hours per day are required
    to reach the current monthly target.
    Used for Close-to-M2 bonus guidance.
    """

    current = contract.get("current_month", {})
    targets = contract.get("targets", {})
    meta = contract.get("meta", {})

    current_diamonds = current.get("diamonds_total", 0)
    total_hours = current.get("hours_total", 0)
    target = targets.get("coins_target")

    # Guard conditions
    if not target or target <= current_diamonds:
        return None

    if total_hours < 1:
        return None

    snapshot_time = meta.get("snapshot_time")
    if not snapshot_time:
        return None

    # Parse date
    dt = datetime.fromisoformat(snapshot_time.replace("Z", ""))
    days_in_month = calendar.monthrange(dt.year, dt.month)[1]
    remaining_days = days_in_month - dt.day

    if remaining_days <= 0:
        return None

    diamonds_per_hour = current_diamonds / total_hours
    remaining_diamonds = target - current_diamonds

    required_hours_per_day = remaining_diamonds / (
        diamonds_per_hour * remaining_days
    )

    return round(required_hours_per_day, 1)
