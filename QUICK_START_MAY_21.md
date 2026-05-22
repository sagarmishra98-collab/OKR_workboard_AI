# Quick Start - May 21, 2026

**Deploy in 25 Minutes** ⏱️

---

## ✅ Pre-Check (2 minutes)

```bash
cd /Users/sagarmishra/Desktop/kr-integrity-agent

# Verify files exist
ls -la .env README.md kr_integrity_agent_slack_bot.py

# Verify .env is NOT tracked
git status .env 2>/dev/null || echo "✅ No git repo yet - good!"

# Test Python works
python3 --version
```

**Expected:** All files exist, Python 3.8+

---

## 🚀 Step 1: GitHub (15 minutes)

### A. Create Repo (3 min)
1. Go to https://github.com/new
2. Name: `kr-integrity-agent`
3. Private repository
4. **NO** README, gitignore, or license
5. Click "Create repository"
6. **Copy the URL** shown

### B. Push Code (12 min)

```bash
# Initialize
git init

# Add files
git add .

# Verify .env excluded
git status | grep -q ".env" && echo "❌ ERROR: .env is tracked!" || echo "✅ Good: .env excluded"

# Commit
git commit -m "Production ready: KR Integrity Agent - 98% coverage

- 50/51 KRs matched (98%)
- 15 teams monitored
- Slack bot integration
- Comprehensive documentation
- Security: Read-only API client"

# Add remote (REPLACE WITH YOUR URL!)
git remote add origin https://github.com/YOUR_USERNAME/kr-integrity-agent.git

# Push
git branch -M main
git push -u origin main
```

### C. Verify (2 min)
1. Go to your GitHub repo URL
2. Check files are there
3. **CRITICAL:** Verify `.env` is **NOT** visible
4. Check README displays correctly

---

## ⏰ Step 2: Cron Job (5 minutes)

```bash
# Find Python path
which python3
# Note the output (usually /usr/local/bin/python3)

# Edit crontab
crontab -e

# Press 1 for nano (or 2 for vim)

# Add this line (Thursday 9 AM):
0 9 * * 4 cd /Users/sagarmishra/Desktop/kr-integrity-agent && /usr/local/bin/python3 kr_integrity_agent_slack_bot.py >> /Users/sagarmishra/Desktop/kr-integrity-agent/cron.log 2>&1

# Save: Ctrl+O, Enter, Ctrl+X (nano) or :wq (vim)

# Verify
crontab -l
```

**Expected:** See your cron job listed

---

## 🧪 Step 3: Test Run (5 minutes)

```bash
cd /Users/sagarmishra/Desktop/kr-integrity-agent

# First: Set demo mode (safer)
# Edit .env and set: DEMO_MODE=true

# Run test
python3 kr_integrity_agent_slack_bot.py
```

**Expected Output:**
```
============================================================
🤖 KR INTEGRITY AGENT - DEMO MODE
============================================================
...
📊 Match Results:
   Matched: 50/51 (98%)
   Not found: 1
...
✅ DEMO COMPLETE
```

**If successful:**
- Edit `.env` and set `DEMO_MODE=false`
- System ready for Thursday!

---

## ✅ Done! (25 minutes total)

- [x] GitHub repo created and pushed
- [x] .env NOT on GitHub (verified)
- [x] Cron job scheduled
- [x] Test run successful
- [x] Demo mode disabled

**Next:** Wait for Thursday 9 AM or trigger manual run

---

## 🔥 Quick Commands

```bash
# Test run (anytime)
cd /Users/sagarmishra/Desktop/kr-integrity-agent && python3 kr_integrity_agent_slack_bot.py

# View cron jobs
crontab -l

# Edit cron jobs
crontab -e

# Watch logs (Thursday after 9 AM)
tail -f /Users/sagarmishra/Desktop/kr-integrity-agent/cron.log

# Check last run
tail -50 /Users/sagarmishra/Desktop/kr-integrity-agent/cron.log
```

---

## 🐛 Troubleshooting

**Issue:** Git push rejected
```bash
git remote remove origin
git remote add origin YOUR_CORRECT_URL
git push -u origin main
```

**Issue:** .env appears on GitHub
```bash
git rm --cached .env
git commit -m "Remove .env"
git push
```

**Issue:** Cron doesn't run
```bash
# Check cron is running
ps aux | grep cron

# Test manually
cd /Users/sagarmishra/Desktop/kr-integrity-agent && python3 kr_integrity_agent_slack_bot.py
```

---

## 📋 Thursday Morning (May 22)

**9:00 AM:** Cron runs automatically

**9:05 AM:** Check the log
```bash
tail -100 /Users/sagarmishra/Desktop/kr-integrity-agent/cron.log
```

**Look for:**
- ✅ 50/51 KRs matched (98%)
- ✅ X stale KRs found
- ✅ X Slack DMs sent
- ✅ No errors

**Ask 1-2 people:** "Did you get my Slack DM about stale KRs?"

---

## 🎉 Success!

You now have a fully automated KR monitoring system!

- **Runs:** Every Thursday at 9 AM
- **Monitors:** 50 out of 51 KRs (98%)
- **Sends:** Individual Slack DMs to stale KR owners
- **Logs:** Everything to cron.log

**For more details:** See `TOMORROW_DEPLOYMENT.md`

---

**Last Updated:** May 20, 2026  
**Total Time:** 25 minutes  
**Status:** Ready to deploy!
