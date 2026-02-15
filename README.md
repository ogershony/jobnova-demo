# JobNova Demo

A collection of AI-powered demos for job search and interview preparation. Each sub-project is a standalone application that tackles a different part of the job-seeking workflow.

## Projects

### [Job Source Agent](./job-source-agent/)

An LLM-powered agent that automatically discovers company career pages and open positions. It scrapes LinkedIn for job listings, then uses an AI-driven browser agent to navigate each company's website and extract career page URLs and specific job opening links.

**Stack:** Python, LangChain/LangGraph, Playwright, OpenAI

[Get started &rarr;](./job-source-agent/README.md)

### [Mock Interview Demo](./mock-interview-demo/)

A real-time voice-based mock interview agent built with LiveKit Agents. It conducts a two-stage conversational interview — introduction followed by past experience — using speech-to-text, an LLM interviewer, and text-to-speech, all streamed over WebRTC.

**Stack:** Python, LiveKit Agents, OpenAI (TTS + LLM), Deepgram (STT)

[Get started &rarr;](./mock-interview-demo/README.md)
