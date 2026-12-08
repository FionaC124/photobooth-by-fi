#!/bin/zsh
# Double-click to start the camera window booth.
# SPACE takes a photo, Q quits.
cd "$(dirname "$0")"
.venv/bin/python booth.py
echo
read -k1 "?Booth closed. Press any key to close this window."
