# Katina — a local AI assistant on the Arduino UNO Q

Katina is a fully local, zero-dependency LLM chat assistant running on an
[Arduino UNO Q](https://docs.arduino.cc/hardware/uno-q/) (Qualcomm Dragonwing
QRB2210). No cloud, no API keys, no internet required: the model runs on the
board itself, and the whole web UI is Python's standard library.

It is also the foundation of a larger project: an LLM-powered amateur radio
packet node on the upcoming Arduino **VENTUNO Q** — AI you can talk to over
AX.25, off-grid. This repo is the working proof that the stack runs on the
Dragonwing platform today.

## What it does

- Runs [Ollama](https://ollama.com) with `qwen2.5:1.5b` on-device
- Serves a chat web UI from a single stdlib-only Python file (no pip installs)
- Keeps a short rolling conversation memory (last 6 messages)
- "Katina" is a custom Ollama model (see `Modelfile`) with a sharp,
  straight-talking persona — honest over agreeable
- Auto-starts at boot via a plain user crontab (`@reboot`), no sudo needed

## Architecture

```
Browser ──▶ app.py (http.server, stdlib) ──▶ Ollama /v1/chat/completions ──▶ qwen2.5:1.5b (on-device)
               :7000                              :11434
```

## Requirements

- Arduino UNO Q 4GB running Debian (tested on Debian 13 "trixie", aarch64)
- Ollama installed to `~/ollama/` (or on `PATH`)
- Python 3.11+ (stdlib only)

## Quickstart

```bash
# 1. Install Ollama and pull the base model
curl -fsSL https://ollama.com/install.sh | sh
ollama pull qwen2.5:1.5b

# 2. Create the Katina model from the Modelfile
ollama create katina -f Modelfile

# 3. Run the UI
python3 chatui/app.py
# → http://localhost:7000
```

Or use `chatui/start.sh`, which idempotently starts both the Ollama server and
the UI, and is safe to add to your user crontab:

```cron
@reboot /home/arduino/chatui/start.sh
```

## Project layout

```
Modelfile        Katina persona definition (Ollama)
chatui/app.py    Web chat UI — stdlib only, ~160 lines
chatui/start.sh  Idempotent auto-start for Ollama + UI
```

## Notes

- The UI and Ollama currently bind `0.0.0.0` (LAN-visible, no auth). For a
  single-user setup, change to `127.0.0.1` in `app.py` and set
  `OLLAMA_HOST=127.0.0.1` in `start.sh`.
- The persona text lives in both `Modelfile` and `app.py` — keep them in sync
  if you edit it.
- First token generation is slow on the UNO Q (~3 tok/s) — that is expected;
  it is a 4 GB board, and the point is that it works at all.

## Roadmap: the VENTUNO Q radio node

This project exists to prove the local-LLM stack on the Dragonwing platform.
The next step is a VENTUNO Q (IQ8, 16 GB) packet-radio node where hams can ask
the AI about propagation, band plans and DX over AX.25 — with the STM32
handling PTT/audio in real time, multi-camera vision, and zero cloud.
Feedback, forks and ideas are very welcome.

## License

MIT — see [LICENSE](LICENSE).
