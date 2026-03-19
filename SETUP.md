# Gmail Daily Digest — Complete Setup Guide

I built this with the help of Claude (Anthropic's AI) and wanted to share it — it's one of those tools I actually use every day.

A free, automated email digest that lands in your inbox every morning. If your Mac was asleep, it fires the moment you open your laptop.

**Free stack:** Gmail API · Groq API (Llama 3.3 70B) · macOS launchd
**Cost:** $0.00 forever
**Setup time:** ~25 minutes

---

## Files in this folder

| File | What it is |
|------|-----------|
| `gmail_digest.py` | The main script that does everything |
| `requirements.txt` | Python packages to install |
| `install_launchd.sh` | One-click installer for the scheduler |
| `com.nick.gmail-digest.plist` | The scheduler config (for reference) |
| `credentials.json` | ⬅ You add this in Phase 3 |

---

## Phase 1 — Get your files in place

### 1.1 — Create your project folder

Open **Finder**, go to your Desktop, and create a new folder called `gmail-digest`.

Move all the files from this download into that folder.

📖 **Why a dedicated folder?** The script saves a file called `token.pickle` after your first login. Keeping everything in one folder makes it easy to find, back up, or delete.

---

### 1.2 — Verify Python is installed

Open **Terminal** (press `Cmd + Space`, type "Terminal", hit Enter).

Run:
```bash
python3 --version
```

You should see something like `Python 3.11.4`. Any version 3.8 or higher is fine.

📖 **Python comes pre-installed on all modern Macs.** You don't need to download anything.

---

## Phase 2 — Install Python dependencies

In Terminal, navigate to your project folder:

```bash
cd ~/Desktop/gmail-digest
```

Then install the required packages:

```bash
pip3 install -r requirements.txt
```

You'll see a bunch of text scroll by as packages download. When it finishes and returns to a prompt, you're good.

📖 **What is pip3?** It's Python's package manager — like an App Store for Python libraries. `requirements.txt` is just a list of packages the script needs. You only do this once.

---

## Phase 3 — Get your free Groq API key

Groq is an AI inference platform that runs open-source models (like Meta's Llama 3.3 70B) blazingly fast. No credit card required — the free tier is genuinely free.

1. Go to [console.groq.com](https://console.groq.com) and sign up for a free account
2. In the left sidebar, click **API Keys**
3. Click **Create API Key**, give it a name like `gmail-digest`
4. Copy the key that appears (it looks like: `gsk_...`) — you only see it once, so copy it now

Now open `gmail_digest.py` in any text editor (TextEdit works, or VS Code if you have it).

Find these two lines near the top:

```python
GROQ_API_KEY = "YOUR_GROQ_API_KEY"
YOUR_EMAIL   = "your@gmail.com"
```

Replace them with your actual values:

```python
GROQ_API_KEY = "gsk_XXXXXXXXXXXXXXXXXXXXXXXX"
YOUR_EMAIL   = "you@gmail.com"
```

Save the file.

📖 **What model is being used?** The script uses `llama-3.3-70b-versatile` — Meta's Llama 3.3 with 70 billion parameters, running on Groq's custom inference hardware. It's one of the best open-source models available and handles summarization and prioritization extremely well. "Open-source" here means the model weights are public — as opposed to closed models like GPT-4 or Claude where the internals are proprietary.

---

## Phase 4 — Set up Gmail API credentials

This is the most involved phase, but you only do it once. This gives the script permission to read and send emails on your behalf.

### 4.1 — Create a Google Cloud project

1. Go to [console.cloud.google.com](https://console.cloud.google.com)
2. Sign in with your Gmail account
3. At the top of the page, click the project dropdown (it might say "Select a project")
4. Click **New Project**
5. Name it `Gmail Digest` (the name doesn't matter, it's just for you)
6. Click **Create** and wait a few seconds

📖 **What is Google Cloud Console?** It's where Google lets developers access their APIs. You're essentially creating a tiny "app" that has permission to access your Gmail. Google requires this so you explicitly authorize what can touch your account.

---

### 4.2 — Enable the Gmail API

1. In the left sidebar, go to **APIs & Services → Library**
2. In the search bar, type `Gmail API`
3. Click on **Gmail API** in the results
4. Click the blue **Enable** button
5. Wait a few seconds for it to activate

📖 **APIs are disabled by default.** Google makes you explicitly turn on each API you want to use — a security measure so you can always see exactly what your project accesses.

---

### 4.3 — Configure the OAuth consent screen

This is what users see when they authorize an app. Since you're the only user, it just needs to be set up minimally.

1. In the left sidebar, go to **APIs & Services → OAuth consent screen**
2. Select **External**, click **Create**
3. Fill in:
   - **App name:** `Gmail Digest`
   - **User support email:** your Gmail address
   - **Developer contact email:** your Gmail address
4. Click **Save and Continue**
5. On the **Scopes** page — click **Save and Continue** (no changes needed)
6. On the **Test users** page:
   - Click **+ Add Users**
   - Enter your Gmail address
   - Click **Add**, then **Save and Continue**
7. Click **Back to Dashboard**

📖 **Why "Test users"?** When an app is in "Testing" mode (which yours will be), only explicitly listed email addresses can authorize it. Adding yourself means you can use it. You never need to publish or verify this app — it's just for your personal use.

---

### 4.4 — Create OAuth credentials

1. In the left sidebar, go to **APIs & Services → Credentials**
2. Click **+ Create Credentials** at the top
3. Choose **OAuth client ID**
4. For **Application type**, select **Desktop app**
5. Name it anything (e.g., `Gmail Digest Desktop`)
6. Click **Create**
7. A popup appears — click the **download icon** (⬇) on the right side
8. You'll get a file with a long name like `client_secret_xxxxx.json`
9. **Rename it to exactly:** `credentials.json`
10. **Move it into your `~/Desktop/gmail-digest/` folder**

📖 **What is credentials.json?** It's a file that identifies your "app" to Google — containing a client ID and secret. The script uses it to start the OAuth login flow. Keep this file private; don't share it or commit it to GitHub.

---

## Phase 5 — Test the script

You're ready for the first run!

In Terminal, make sure you're in your project folder:
```bash
cd ~/Desktop/gmail-digest
```

Run the script:
```bash
python3 gmail_digest.py
```

**What happens next:**
1. A browser window opens asking you to sign in to Google
2. You may see a warning: *"Google hasn't verified this app"* — click **Advanced → Go to Gmail Digest (unsafe)**. This is normal for personal developer apps that haven't gone through Google's verification process. Since you created this app yourself, it's safe.
3. Check the boxes to grant read and send permissions
4. Click **Continue**
5. The browser shows a success message — you can close it
6. Back in Terminal, you'll see the script running
7. Check your inbox — your first digest should arrive within 30 seconds!

📖 **What is token.pickle?** After you authorize, the script saves your login token to `token.pickle`. Future runs use this file silently — no browser needed. As long as this file exists, the script never asks you to log in again.

---

## Phase 6 — Set up automatic runs with launchd

Now for the magic: making this happen automatically every morning.

**launchd is macOS's built-in job scheduler.** Unlike cron (the older Unix scheduler), launchd is smarter about sleep — if your Mac was asleep when the job was scheduled to run, it fires the job the moment you open your laptop.

### 6.1 — Run the installer

Still in Terminal, in your project folder:

```bash
bash install_launchd.sh
```

The script will:
- Find your Python installation automatically
- Generate the correct plist file with your actual file paths
- Install it into `~/Library/LaunchAgents/` (where macOS looks for user-level scheduled jobs)
- Activate it immediately

You should see a success message with a green checkmark.

📖 **What is a .plist file?** It's an XML configuration file that macOS uses for many things — including defining scheduled jobs. Think of it as a recipe that tells launchd: "Run this Python script, at this time, and log output here."

📖 **What is ~/Library/LaunchAgents/?** This is a special folder macOS watches automatically. Any `.plist` file placed here and loaded with `launchctl` becomes an active job. Your user-level scheduled tasks live here — separate from system-wide tasks in `/Library/LaunchDaemons/`.

---

### 6.2 — Verify it's loaded

Confirm launchd knows about your job:

```bash
launchctl list | grep gmail
```

You should see a line containing `com.nick.gmail-digest`. If you see it, you're set.

---

### 6.3 — Test a manual trigger (optional but satisfying)

If you want to confirm the scheduled job works end-to-end (not just the script directly):

```bash
launchctl start com.nick.gmail-digest
```

This triggers it on demand, just like the scheduler would. Check your inbox.

---

### 6.4 — Check logs anytime

If something ever seems off, check the log files:

```bash
# Normal output
cat /tmp/gmail-digest.log

# Errors (check this first if no email arrives)
cat /tmp/gmail-digest-error.log
```

---

## Phase 7 — You're done 🎉

From now on:
- Every morning at 8AM, your digest fires automatically if your Mac is awake
- If your Mac is asleep, it fires the moment you open your laptop
- You'll get one clean email: urgent items first, then good-to-knows, then noise

---

## Useful commands to remember

| What you want to do | Command |
|---------------------|---------|
| Run the digest manually | `python3 ~/Desktop/gmail-digest/gmail_digest.py` |
| Trigger via launchd manually | `launchctl start com.nick.gmail-digest` |
| Check if job is loaded | `launchctl list \| grep gmail` |
| Stop/pause the job | `launchctl unload ~/Library/LaunchAgents/com.nick.gmail-digest.plist` |
| Resume the job | `launchctl load ~/Library/LaunchAgents/com.nick.gmail-digest.plist` |
| View output logs | `cat /tmp/gmail-digest.log` |
| View error logs | `cat /tmp/gmail-digest-error.log` |

---

## Troubleshooting

**"credentials.json not found"**
Make sure it's named exactly `credentials.json` (no extra words) and is inside `~/Desktop/gmail-digest/`.

**Browser shows "Access blocked: Gmail Digest has not completed the Google verification process"**
Click **Advanced** → **Go to Gmail Digest (unsafe)**. This warning appears for unverified developer apps. Since you made this app, it's safe.

**Script runs but no email arrives**
Check error logs: `cat /tmp/gmail-digest-error.log`. Usually a typo in `YOUR_EMAIL` or an issue with Gmail API permissions.

**"ModuleNotFoundError"**
Re-run `pip3 install -r requirements.txt` from inside the `gmail-digest` folder.

**Digest stopped arriving after a few months**
Your `token.pickle` may have expired. Delete it and run the script manually once — it'll open the browser to re-authorize.

---

*Built with Claude + Gmail API + Groq (Llama 3.3 70B). Scheduled with macOS launchd. Cost: $0.*
