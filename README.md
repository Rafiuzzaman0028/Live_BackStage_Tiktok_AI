# AI Performance System v1.0

## Status: ❄️ FROZEN (v1.0)

This document defines the **canonical contracts, logic boundaries, and guarantees** for the **TikTok Live Agency Performance AI**.

Once frozen, **any change requires versioning** (v1.1, v2.0, etc.).

---

## 1. System Overview

The system consists of **two independent but complementary AI pipelines**:

1. **Daily AI** – evaluates ongoing performance, risks, and opportunities
2. **Month-Start AI** – sets new monthly targets and sends onboarding messages

They are intentionally **decoupled**.

---

## 2. Folder Structure (Canonical)

```text
data/
├── raw/
│   ├── snapshots/              # Daily AI inputs
│   │   ├── creator.json
│   │   └── manager.json
│   └── previous_month/         # Month-Start AI inputs
│       ├── creator.json
│       └── manager.json
│
└── processed/
    ├── notifications/          # Daily AI outputs
    │   ├── creator.json
    │   ├── manager.json
    │   └── admin.json
    │
    └── month_start/            # Month-Start AI outputs
        ├── creator_targets.json
        ├── manager_targets.json
        └── welcome_messages.json
```

⚠️ **Only test runners write files**. No other module may write to disk.

---

## 3. DAILY AI (v1.0)

### Purpose

* Detect daily performance status
* Identify risks and opportunities
* Provide actionable guidance

### Inputs

```
data/raw/snapshots/creator.json
data/raw/snapshots/manager.json
```

### Outputs

```
data/processed/notifications/creator.json
data/processed/notifications/manager.json
data/processed/notifications/admin.json
```

Each output contains:

* `snapshot_time`
* Role-specific arrays or objects
* Embedded alerts (no separate alert files)

---

### 3.1 Creator Scenarios (Frozen)

| Scenario          | Meaning                                |
| ----------------- | -------------------------------------- |
| behind_target     | Significantly under target or activity |
| exceeding_target  | Performance exceeds expectations       |
| close_to_M2       | Near M2 milestone (85–99%)             |
| bonus_opportunity | Eligible for bonus if M2 reached       |
| low_activity_risk | Insufficient live days or hours        |

---

### 3.2 Manager Scenarios (Frozen – Option B)

| Scenario                   | Trigger                   |
| -------------------------- | ------------------------- |
| team_underperforming       | ≥2 creators behind        |
| multiple_inactive_creators | ≥2 low activity creators  |
| strong_team_momentum       | ≥1 creator near milestone |

---

### 3.3 Admin Scenarios (Frozen)

| Scenario        | Trigger                     |
| --------------- | --------------------------- |
| agency_at_risk  | ≥2 managers underperforming |
| agency_thriving | ≥2 managers with momentum   |

---

## 4. MONTH-START AI (v1.0)

### Purpose

* Assign new monthly targets
* Generate onboarding messages
* Reset monthly context

### Inputs

```
data/raw/previous_month/creator.json
data/raw/previous_month/manager.json
```

### Outputs

```
data/processed/month_start/creator_targets.json
data/processed/month_start/manager_targets.json
data/processed/month_start/welcome_messages.json
```

---

### 4.1 Creator Targets

Each creator receives:

* `performance_milestone` (M0.5 / M1 / M2)
* `reward_status` (M1R applied if applicable)
* New target diamonds

Milestone mapping:

| Milestone | Diamonds |
| --------- | -------- |
| M0.5      | 75,000   |
| M1        | 150,000  |
| M2        | 500,000  |

---

### 4.2 Manager Targets

Each manager receives:

* Sum of assigned creator targets
* One record per manager

---

### 4.3 Month-Start Messages (Typed)

| Role    | Type                    | Purpose                    |
| ------- | ----------------------- | -------------------------- |
| creator | month_start_target      | Inform new personal target |
| manager | month_start_team_target | Inform team target         |
| admin   | month_start_overview    | Confirm month rollover     |

⚠️ Exactly **one admin message per month**.

---

## 5. Determinism & Guarantees

* Same input → same output
* No randomness
* No external state
* No persistence outside runners

---

## 6. What Is Frozen

✅ Scenario thresholds
✅ Output schemas
✅ Folder structure
✅ Alert embedding strategy

🚫 Do not change without version bump.

---

## 7. Versioning Policy

* Current version: **v1.0**
* Any schema or logic change → **v1.1+**

---

## 8. Ownership & Handoff

This system is ready for:

* Backend ingestion
* Frontend integration
* Production deployment

No further logic changes are required.

---
---

## 9. v1.1.3 – Daily AI Messaging Upgrade (Frozen)

**Status:** ❄️ FROZEN  
**Release type:** Stable incremental upgrade  
**Backward compatible:** ✅ Yes (v1.0 inputs & outputs remain valid)

### What changed from v1.0

v1.1.3 introduces **intelligent, metric-aware daily messaging** while preserving
all canonical contracts defined in v1.0.

No schema-breaking changes were made.

### Key Improvements

#### ✅ Milestone-Aware Daily Logic (Option B)
- Creators who already achieved a milestone (M0.5 / M1 / M2) are **not falsely flagged**
- Regression is detected only when:
  - performance drops below proven level **and**
  - activity is insufficient

#### ✅ Correct Daily Metrics
- Daily progress is calculated against the **appropriate milestone target**
- Percentage-based insights added:
  - `target_progress_percent`
  - `expected_progress_percent`
  - `gap_percent`
- Activity-days ratio normalized and fixed

#### ✅ Intelligent Messaging (Daily AI Only)
Creator, Manager, and Admin messages are now:
- Metric-driven (percentages, ratios)
- Situation-aware (performance vs activity)
- Non-static and explainable
- Deterministic (same input → same output)

Message intelligence is implemented via **rule-based AI scaffolding**  
(not free-text generative AI), ensuring:
- consistency
- scalability (1,000+ creators)
- zero hallucination risk

#### ✅ No Change To:
- Month-Start AI logic
- Input/output schemas
- Folder structure
- Scenario thresholds
- Alert embedding strategy

### Guarantees (v1.1.3)

- Safe for new creators and managers
- Safe for scale (1,200+ creators, 10–20 managers)
- No regression from v1.0 behavior
- Deterministic and auditable

### Versioning Note

v1.1.3 is now the **canonical baseline** for Daily AI behavior.

Any future changes (e.g. Coaching AI, message variation pools)  
**must be released as v1.2+**.

---

**END OF DOCUMENT – AI PERFORMANCE SYSTEM v1.1.3**



