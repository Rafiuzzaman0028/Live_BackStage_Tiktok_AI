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

**END OF DOCUMENT – AI PERFORMANCE SYSTEM v1.0**
