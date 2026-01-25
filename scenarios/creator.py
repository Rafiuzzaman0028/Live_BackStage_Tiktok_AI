def evaluate_creator_scenarios(contract: dict) -> dict:
    """
    Canonical daily creator scenario evaluation.
    Deterministic, early-month safe, and business-aligned.
    """

    progress = contract.get("progress", {})
    pace = contract.get("pace_analysis", {})
    historical = contract.get("historical_comparison", {})
    current_month = contract.get("current_month", {})
    targets = contract.get("targets", {})

    # --- Core values ---
    diamonds = current_month.get("diamonds_total", 0)
    hours_total = current_month.get("hours_total", 0.0)
    valid_days = current_month.get("valid_days", 0)

    coins_target = targets.get("coins_target") or 500_000

    last_month_delta = (
        historical.get("delta_vs_last_month", {})
        .get("coins_pct", 0)
    )

    # --- Progress calculation (safe even if progress not precomputed) ---
    coins_progress_pct = (
        (diamonds / coins_target) * 100
        if coins_target > 0 else 0
    )

 
    # ACHIEVED MILESTONE FLOOR & PERFORMANCE BAND(DAILY)

    achieved_milestone = None
    if diamonds >= 500_000:
        achieved_milestone = "M2"
    elif diamonds >= 150_000:
        achieved_milestone = "M1"
    elif diamonds >= 75_000:
        achieved_milestone = "M0.5"

    milestone_floor = {
        "M0.5": 75_000,
        "M1": 150_000,
        "M2": 500_000
    }.get(achieved_milestone, 0)

    behind_target = (
        diamonds < max(milestone_floor, coins_target * 0.4)
        and (valid_days < 5 or hours_total < 8)
    )


    close_to_target = 85 <= coins_progress_pct < 100

    exceeding_target = diamonds >= coins_target * 1.1


    # TREND ANALYSIS


    declining_vs_last_month = last_month_delta < -10
    improving_trend = last_month_delta > 10

 
    # ACTIVITY RISK


    low_activity_risk = valid_days < 3 or hours_total < 5

 
    # M2 BONUS LOGIC (UNCHANGED)


    M2_TARGET = 500_000
    CLOSE_TO_M2_THRESHOLD = 0.85  # 85%

    close_to_M2 = False
    bonus_opportunity = False

    if diamonds >= int(M2_TARGET * CLOSE_TO_M2_THRESHOLD) and diamonds < M2_TARGET:
        close_to_M2 = True
        bonus_opportunity = True

    return {
        "behind_target": behind_target,
        "close_to_target": close_to_target,
        "exceeding_target": exceeding_target,
        "milestone_near": close_to_target,

        "declining_vs_last_month": declining_vs_last_month,
        "improving_trend": improving_trend,
        "low_activity_risk": low_activity_risk,

        "close_to_M2": close_to_M2,
        "bonus_opportunity": bonus_opportunity
    }
