#!/bin/bash
# Katina auto-start: Ollama server + web chat UI (no sudo needed, runs at boot via @reboot cron)
export PATH="$HOME/ollama/bin:$PATH"

# Start Ollama server if not already running
if ! curl -s -m 2 http://127.0.0.1:11434/ >/dev/null 2>&1; then
  setsid nohup env OLLAMA_HOST=0.0.0.0 "$HOME/ollama/bin/ollama" serve >>"$HOME/ollama/serve.log" 2>&1 </dev/null &
fi

# Start web chat UI if not already running
if ! curl -s -m 2 http://127.0.0.1:7000/ >/dev/null 2>&1; then
  setsid nohup python3 "$HOME/chatui/app.py" >>"$HOME/chatui/app.log" 2>&1 </dev/null &
fi

exit 0
