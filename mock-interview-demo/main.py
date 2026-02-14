import logging

from dotenv import load_dotenv
from livekit.agents import AgentServer, AgentSession, JobContext, JobProcess, cli, inference
from livekit.plugins import openai as openai_tts
from livekit.plugins import silero

from agents.introduction import IntroductionAgent
from config import LLM_MODEL, STT_MODEL, TTS_VOICE
from interview_state import InterviewState

load_dotenv(dotenv_path=".env.local")

logger = logging.getLogger("mock-interview")
logger.setLevel(logging.INFO)

server = AgentServer()


def prewarm(proc: JobProcess):
    proc.userdata["vad"] = silero.VAD.load()


server.setup_fnc = prewarm


@server.rtc_session()
async def entrypoint(ctx: JobContext):
    ctx.log_context_fields = {"room": ctx.room.name}

    session = AgentSession(
        vad=ctx.proc.userdata["vad"],
        stt=inference.STT(model=f"deepgram/{STT_MODEL}"),
        llm=inference.LLM(model=f"openai/{LLM_MODEL}"),
        tts=openai_tts.TTS(model="tts-1", voice=TTS_VOICE),
        userdata=InterviewState(),
    )

    await session.start(agent=IntroductionAgent(), room=ctx.room)
    await ctx.connect()


if __name__ == "__main__":
    cli.run_app(server)
