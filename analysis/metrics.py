#analysis/metrics.py

def calculate_progress(
    diamonds_earned: int,
    diamonds_target: int,
    live_days: int,
    live_hours: float
) -> dict:
    """
    Calculate progress and remaining values.
    """

    coins_progress_pct = (
        (diamonds_earned / diamonds_target) * 100
        if diamonds_target > 0 else 0.0
    )

    return {
        "coins_progress_pct": round(coins_progress_pct, 2),
        "hours_progress_pct": 0.0,  # target added later
        "valid_days_progress_pct": 0.0,  # target added later
        "coins_remaining": max(diamonds_target - diamonds_earned, 0),
        "hours_remaining": None,
        "days_remaining_in_month": None
    }
