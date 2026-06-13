# Gmail Daily Digest

A free, automated digest that summarizes your last 24 hours of email and lands in your inbox every morning. If your Mac was asleep, it fires the moment you open your laptop.

**Stack:** Gmail API · Groq API (Llama 3.3 70B) · macOS launchd
**Cost:** $0.00
**Setup:** about 25 minutes

## How it works

A Python script pulls your recent Gmail, summarizes it with an LLM, and emails you a clean digest. A macOS `launchd` job runs it on a schedule and catches up automatically when your Mac wakes.

## Set it up yourself

Full step-by-step instructions are in [SETUP.md](SETUP.md).

## What's in here

| File | What it is |
|------|------------|
| `gmail_digest.py` | The main script that does everything |
| `requirements.txt` | Python dependencies |
| `install_launchd.sh` | One-click scheduler installer |
| `com.nick.gmail-digest.plist` | The scheduler config |
