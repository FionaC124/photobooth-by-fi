#!/bin/zsh
# Double-click, then drag a photo into this window and press Return.
cd "$(dirname "$0")"
while true; do
  echo
  read "photo?Drag a photo here and press Return (or just Return to quit): "
  [[ -z "$photo" ]] && break
  photo="${photo%"${photo##*[![:space:]]}"}"   # drop trailing space from dragging
  photo="${(Q)photo}"                          # undo the \ escapes Terminal adds
  .venv/bin/python main.py "$photo"
done
