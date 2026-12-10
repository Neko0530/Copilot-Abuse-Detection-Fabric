# Copilot Abuse Detection — Microsoft Fabric + Power BI

Detects and investigates abuse of an AI coding assistant ("Copilot"): scripted bots, shared accounts,
stolen tokens, people dodging usage limits, prompt-injection attacks, policy violations and coordinated
fraud rings. Built end to end in **Microsoft Fabric** with beginner-friendly **PySpark**, **simple SQL**
and a **3-page Power BI report**.

![Overview](images/06_overview.png)

## What the project does

| Abuse pattern | Signal used (plain English) | Data |
|---|---|---|
| Credential / token misuse | Confirmed takeover, or a login from a known attacker IP **and** from 2+ countries | Real (RBA) |
| Account sharing | Same account logs in from 2+ countries on the same day | Real (RBA) |
| Scripted / automated usage | Clockwork request timing **and** requests blocked by the plan limit | Generated |
| Usage-limit evasion | 3+ Free accounts on one device, each stopping just under the limit | Generated |
| Coordinated fraud | 3+ paid accounts sharing one payment card | Generated |
| Prompt injection | 3+ attack prompts sent | Real text (SPML) |
| Content-policy violation | Any attack prompt rated severity 7–10 | Real text (SPML) |

Each account gets a 1/0 flag per pattern, a **0–100 risk score**, a **risk tier** (High / Medium / Low / Clean)
and a **main abuse type** with a recommended action.

## Data

| Source | What it is | Used for |
|---|---|---|
| [RBA Login Dataset](https://github.com/das-group/rba-dataset) (Wiefling et al., 2022) | 33M login attempts synthesised from a real SSO service with 3.3M users, with labels for attacker IPs and confirmed account takeovers | `logins` table (2% sample of users + every takeover user) |
| [SPML Chatbot Prompt Injection](https://huggingface.co/datasets/reshabhs/SPML_Chatbot_Prompt_Injection) (MIT) | 16,012 chatbot prompts labelled safe / injection with a 0–10 severity | `prompts` table |
| Generated in the notebook | Copilot plan, price, daily limit, device and card IDs, daily request counts | `accounts`, `daily_usage` |

No public dataset of real Copilot abuse exists, so plan/billing and usage counts are generated with a fixed
random seed and **known abuse patterns are planted** on purpose. That lets the SQL rules be checked against
a ground truth. Login dates were shifted forward 5 years (2020 → 2025) so the demo reads as current.

## Architecture

```
Zenodo (RBA zip) ─┐                          ┌─ sig_logins, sig_sharing ─┐
Hugging Face ─────┤→ Lakehouse Files → Spark ┤─ sig_usage, sig_device,  ├→ account_flags → account_risk ─→ Semantic model → Power BI
                  │   (notebook)     tables  └─ sig_card, sig_prompts ──┘                  account_abuse    (Direct Lake)
```

**Lakehouse tables:** `logins`, `accounts`, `daily_usage`, `prompts` → signal tables → `account_flags`,
`account_risk`, `account_abuse`.

## Code (all beginner level)

| File | Step |
|---|---|
| `code/c1_download.py` | Download both datasets into the lakehouse Files folder |
| `code/c2_logins.py` | `spark.read.csv` + one Spark SQL query → 2% sample → `logins` table |
| `code/c3_accounts.py` … `c6_save.py` | Simple pandas: plans, planted patterns, daily usage, prompts, save |
| `code/c7_signals.sql` | One small `GROUP BY` table per signal |
| `code/c8_flags.sql` | `CASE WHEN` flags, risk score, tier, abuse list (`UNION ALL`) |
| `code/c9_check.sql`, `c10_takeover.sql` | Check the rules against planted and real labels |
| `code/model.tmdl` | Relationships + DAX measures, applied in one paste in TMDL view |
| `code/warm_light_theme.json` | Light, warm report theme (View → Themes → Browse) |

## Results

| Check | Result |
|---|---|
| Accounts scored | ~86,000 |
| Flagged (any rule) | 3,051 (3.5%) — 93 High, 2,825 Medium, 153 Low |
| Planted patterns caught | fraud ring 150/150, prompt injection 1,300/1,300, limit evasion 231/240, scripted 940/1,000 |
| **Real** account takeovers caught | 86 of 138 (62%) using only attacker-IP + country signals; 187 of 86K clean accounts also flagged |
| Revenue at risk (plan price of flagged accounts) | about $16K |

The takeover check is the honest one: those labels come from the real dataset, not from the generator.

![Rule check](images/02_rule_check.png)
![Takeover check](images/03_takeover_check.png)

## Report

1. **Overview** – KPI cards, abuse cases by type, flagged accounts by plan, daily requests vs blocked
   requests, 4 slicers, page navigator and a "Clear all slicers" button.
2. **Investigation** – ranked table of flagged accounts, decomposition tree, "High Risk Only" bookmark.
3. **Account Detail** (hidden, drill-through) – right-click any account → login history, countries,
   attacker-IP logins, usage trend and the recommended action.

![Investigation](images/07_investigation.png)
![High risk bookmark](images/08_bookmark.png)
![Account detail](images/09_account_detail.png)

## Reproduce

1. Create a lakehouse `CopilotAbuse` and a notebook attached to it.
2. Paste `code/c1…c10` into cells in order and run all (about 10 minutes).
3. Lakehouse → **New semantic model** → pick `account_risk`, `account_abuse`, `daily_usage`, `logins`.
4. Open the model → **TMDL view** → paste `code/model.tmdl` → **Apply**, then **Refresh** the model so the
   new relationships work. Set `account_id` to *Summarize by: None* in every table.
5. Import `code/warm_light_theme.json` and build the 3 pages (step-by-step PDF in `docs/`).

## Credits

- Wiefling, Jørgensen, Thunem, Lo Iacono. *Pump Up Password Security! Evaluating and Enhancing Risk-Based
  Authentication on a Real-World Large-Scale Online Service.* ACM TOPS 2022.
- Sharma et al. *SPML: A DSL for Defending Language Models Against Prompt Attacks*, 2024 (SPML dataset).

"Copilot" here means a generic AI coding assistant used as a case study. This is a portfolio project with
public and generated data, not real Microsoft or GitHub telemetry.
