#!/bin/zsh
# Double-click to start the web booth and open it in your browser.
# Keep this window open while the booth is in use. Close it to stop.
cd "$(dirname "$0")"

if lsof -iTCP:5001 -sTCP:LISTEN >/dev/null 2>&1; then
  echo "The booth is already running. Opening it..."
  open http://localhost:5001
  exit 0
fi

# Open the page once the server is ready.
( for i in {1..30}; do
    sleep 1
    if curl -s -o /dev/null http://127.0.0.1:5001/; then open http://localhost:5001; break; fi
  done ) &

.venv/bin/python app.py
