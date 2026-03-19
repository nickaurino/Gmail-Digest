#!/bin/bash
# ─────────────────────────────────────────────────────────────────────────────
# install_launchd.sh
# Automatically sets up the launchd job for Gmail Digest.
# Run this once after you've configured gmail_digest.py.
#
# Usage:  bash install_launchd.sh
# ─────────────────────────────────────────────────────────────────────────────

set -e  # stop immediately if any command fails

echo ""
echo "🔧 Gmail Digest — launchd Installer"
echo "────────────────────────────────────"

# ── 1. Find this script's folder (where gmail_digest.py lives) ───────────────
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DIGEST_SCRIPT="$SCRIPT_DIR/gmail_digest.py"

if [ ! -f "$DIGEST_SCRIPT" ]; then
    echo "❌  Could not find gmail_digest.py in: $SCRIPT_DIR"
    echo "    Make sure install_launchd.sh and gmail_digest.py are in the same folder."
    exit 1
fi

echo "✅  Found gmail_digest.py at: $DIGEST_SCRIPT"

# ── 2. Find python3 ──────────────────────────────────────────────────────────
PYTHON_PATH=$(which python3)

if [ -z "$PYTHON_PATH" ]; then
    echo "❌  python3 not found. Please install Python 3 first."
    exit 1
fi

echo "✅  Found Python 3 at: $PYTHON_PATH"

# ── 3. Build the plist file ──────────────────────────────────────────────────
PLIST_DIR="$HOME/Library/LaunchAgents"
PLIST_FILE="$PLIST_DIR/com.nick.gmail-digest.plist"

mkdir -p "$PLIST_DIR"

cat > "$PLIST_FILE" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.nick.gmail-digest</string>

    <key>ProgramArguments</key>
    <array>
        <string>$PYTHON_PATH</string>
        <string>$DIGEST_SCRIPT</string>
    </array>

    <key>StartCalendarInterval</key>
    <dict>
        <key>Hour</key>
        <integer>8</integer>
        <key>Minute</key>
        <integer>0</integer>
    </dict>

    <key>StandardOutPath</key>
    <string>/tmp/gmail-digest.log</string>

    <key>StandardErrorPath</key>
    <string>/tmp/gmail-digest-error.log</string>

    <key>RunAtLoad</key>
    <false/>
</dict>
</plist>
EOF

echo "✅  Created plist at: $PLIST_FILE"

# ── 4. Unload any old version, then load the new one ────────────────────────
launchctl unload "$PLIST_FILE" 2>/dev/null || true
launchctl load "$PLIST_FILE"

echo "✅  launchd job loaded successfully"
echo ""
echo "────────────────────────────────────"
echo "🎉  All done! Your digest will run at 8AM every day."
echo "    If your Mac is asleep at 8AM, it'll fire when you open your laptop."
echo ""
echo "    To test it right now, run:"
echo "    python3 \"$DIGEST_SCRIPT\""
echo ""
echo "    To check logs later:"
echo "    cat /tmp/gmail-digest.log"
echo "    cat /tmp/gmail-digest-error.log"
echo "────────────────────────────────────"
