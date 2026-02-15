# Mock Interview Demo

A real-time voice-based mock interview agent built with [LiveKit Agents](https://docs.livekit.io/agents/). It conducts a two-stage conversational interview — introduction followed by past experience — using speech-to-text, an LLM interviewer, and text-to-speech, all streamed over WebRTC.

## What It Does

1. **Introduction stage** — A warm, conversational agent greets the candidate, asks them to introduce themselves, and asks 1-2 follow-up questions about their background.
2. **Past experience stage** — The agent transitions to discussing the candidate's most significant projects, probing into challenges, outcomes, and lessons learned.
3. **Wrap-up** — The agent provides encouraging feedback, thanks the candidate, and ends the session.

Each stage has configurable time limits and fallback timers that ensure the interview progresses even if the LLM doesn't trigger a transition on its own.

## Requirements

- Python 3.10+
- A [LiveKit Cloud](https://cloud.livekit.io/) account (or self-hosted LiveKit server)
- An [OpenAI API key](https://platform.openai.com/api-keys) (for TTS)
- A [Deepgram API key](https://console.deepgram.com/) (for STT)

## Installation

```bash
pip install -e .
```

Create a `.env.local` file in the project root:

```
LIVEKIT_URL=wss://your-project.livekit.cloud
LIVEKIT_API_KEY=...
LIVEKIT_API_SECRET=...
OPENAI_API_KEY=sk-...
DEEPGRAM_API_KEY=...
```

## Configuration

Edit `config.py` to adjust:

| Parameter | Default | Description |
|---|---|---|
| `LLM_MODEL` | `"gpt-4.1-mini"` | LLM used for the interviewer agent |
| `STT_MODEL` | `"nova-3"` | Deepgram speech-to-text model |
| `TTS_VOICE` | `"ash"` | OpenAI TTS voice |
| `INTRODUCTION_TIMEOUT` | `180` (3 min) | Max time for the introduction stage |
| `EXPERIENCE_TIMEOUT` | `300` (5 min) | Max time for the experience stage |
| `EXPERIENCE_WRAPUP_NUDGE` | `210` (3.5 min) | When to nudge the agent to start wrapping up |

## Usage

```bash
python main.py dev
```

This starts the LiveKit agent server in development mode. Connect a frontend client to your LiveKit room to begin the interview.

## Project Structure

```
mock-interview-demo/
├── main.py              # Entry point — configures and starts the LiveKit agent server
├── config.py            # Model, voice, and timing configuration
├── interview_state.py   # Shared interview state (stage, candidate info, projects)
├── stage_timer.py       # Async fallback timer for stage transitions
└── agents/
    ├── introduction.py  # Stage 1 — self-introduction agent
    └── experience.py    # Stage 2 — past experience discussion agent
```
