# KR Integrity Agent — Workboard OKR Alert System

An automated tool that checks if OKRs in Workboard have been updated in the last 7 days, and sends a Slack nudge to the owner if they haven't. Runs every Thursday so leadership scorecards are fresh before Friday reviews.

---

## The Problem

At GHX, the Technology team manages OKRs in Workboard. The standard is simple: every KR must be updated by Thursday EOD so the CTO can review scorecards on Friday before his weekly meeting.

In practice, people forget. Managers end up manually chasing updates. Leadership reviews happen with stale data. The fix shouldn't require a manager to become a reminder bot.

---

## What This Does

- Connects to Workboard via API and pulls all active KRs from the Technology scorecard
- Checks when each KR was last updated
- Flags any KR that hasn't been touched in 7+ days
- Sends a direct Slack message to the KR owner with the KR name and how many days it's been stale
- Logs every action — what was checked, what was sent, any errors

One script. Run it Thursday morning. Done.

---

## What I Built and How

I'm not a developer. I identified this operational gap, designed the solution, and built it using Claude Code (AI-assisted coding inside VS Code).

**My role:**
- Defined the problem and success criteria
- Designed the alert logic and message format
- Navigated API authentication challenges with Workboard
- Debugged token permission issues end-to-end
- Coordinated with IT and Workboard support to get the right API access

**Tech stack:**
- Python 3
- Workboard REST API (`myworkboard.com/wb/apis/`)
- Slack Incoming Webhook
- `python-dotenv` for credential management
- Virtual environment (Mac/Linux compatible)

---

## Project Status

| Component | Status |
|---|---|
| Script built and tested locally | ✅ Done |
| Slack webhook configured and approved | ✅ Done |
| Workboard API connection established | ✅ Done |
| Correct API endpoint identified | ✅ Done |
| Data Admin Token obtained | ✅ Done |
| Metrics API scope unblocked | ⏳ Pending Workboard support |
| First live run | ⏳ Pending above |
| Weekly cron schedule | ⏳ Next step after live run |

**Current blocker:** Workboard's `/metric/list` endpoint requires a specific API scope that their support team is working to enable on our account. All code is complete and ready.

---

## How to Run It

```bash
# 1. Clone the repo and navigate to the folder
cd kr-integrity-agent

# 2. Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# 3. Install dependencies
pip3 install -r requirements.txt

# 4. Add your credentials to .env
# (see .env.example)

# 5. Run
python3 kr_integrity_agent.py
```

---

## Environment Setup

Create a `.env` file with:

```
WORKBOARD_API_TOKEN=your_data_admin_token
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/your/webhook/url
WORKBOARD_SCORECARD_ID=your_scorecard_id
```

---

## What Good Output Looks Like

```
Fetching KRs from Workboard...
✅ KR "Reduce cloud costs" — updated 2 days ago. OK.
⚠️  KR "Ship API v2" — last updated 9 days ago. Sending nudge...
✅ Slack message sent to @owner
Done. 1 nudge sent out of 12 KRs checked.
```

---

## What's Next

- Automate weekly runs via cron (`0 9 * * 4` — 9 AM every Thursday)
- Add escalation if a KR is stale for 14+ days (pings the manager too)
- Optional: Slack slash command so anyone can check their own KR status on demand
- Optional: Weekly summary digest sent to the leadership Slack channel

---

## Why This Matters

Before this: managers manually track who's updated their OKRs and chase people individually.

After this: one automated script handles it. Leaders get a direct, friendly nudge. Scorecards are current. No manual work.

Target outcome: 50%+ reduction in stale KRs within the first month.

---

## Lessons Learned

API access in enterprise tools is more complex than it looks. Workboard's permission model doesn't support read-only API tokens — the Data Admin Token gives full access or nothing. Getting that approved required navigating IT security, Workboard support, and internal approvals. The code was the easy part.
