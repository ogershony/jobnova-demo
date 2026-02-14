from __future__ import annotations

import logging
import time

from livekit.agents import Agent, RunContext, function_tool

from config import INTRODUCTION_TIMEOUT
from interview_state import InterviewStage, InterviewState
from stage_timer import StageTimer

logger = logging.getLogger("introduction-agent")

INSTRUCTIONS = """\
You are a warm, professional interviewer conducting the self-introduction portion \
of a mock interview.

YOUR TASK:
1. Greet the candidate warmly and ask them to introduce themselves.
2. Listen carefully to their introduction.
3. Ask 1-2 natural follow-up questions about their background (e.g. education, \
general career path, what drew them to their field).
4. Do NOT ask about specific projects or detailed work experience yet — that comes \
in the next stage.
5. Once you have a good sense of who the candidate is, call record_candidate_info \
to save their details, then call transition_to_experience to move on.

STYLE:
- Be conversational and encouraging.
- Ask one question at a time.
- Keep your responses concise — this is a conversation, not a lecture.
- Make the candidate feel comfortable and at ease.
"""


class IntroductionAgent(Agent):
    def __init__(self, **kwargs) -> None:
        super().__init__(instructions=INSTRUCTIONS, **kwargs)
        self._timer: StageTimer | None = None

    async def on_enter(self) -> None:
        userdata: InterviewState = self.session.userdata
        userdata.current_stage = InterviewStage.INTRODUCTION
        userdata.stage_start_time = time.time()
        userdata.transition_triggered = False

        self._timer = StageTimer(self.session, INTRODUCTION_TIMEOUT)
        self._timer.start(self._on_timeout)

        self.session.generate_reply(
            instructions="Greet the candidate warmly and ask them to introduce themselves."
        )

    async def on_exit(self) -> None:
        if self._timer is not None:
            self._timer.cancel()

    async def _on_timeout(self) -> None:
        """Timer fallback — transition to experience stage."""
        from agents.experience import PastExperienceAgent

        next_agent = PastExperienceAgent(chat_ctx=self.chat_ctx)
        await self.session.generate_reply(
            instructions="Time is up for introductions. Smoothly wrap up this section — "
            "briefly summarize what you've learned about the candidate, "
            "then let them know you'd like to move on to discussing their past experience.",
            allow_interruptions=False,
        )
        self.session.update_agent(next_agent)

    @function_tool
    async def record_candidate_info(
        self,
        context: RunContext[InterviewState],
        name: str,
        background_summary: str,
    ):
        """Record the candidate's name and background summary.

        Args:
            name: The candidate's name.
            background_summary: Brief summary of their background and introduction.
        """
        userdata = context.userdata
        userdata.candidate_name = name
        userdata.candidate_background_summary = background_summary
        logger.info("Recorded candidate: %s — %s", name, background_summary)

    @function_tool
    async def transition_to_experience(
        self,
        context: RunContext[InterviewState],
        introduction_summary: str,
    ):
        """Transition to the past experience stage of the interview. Call this when the
        introduction is complete and you're ready to move on.

        Args:
            introduction_summary: Brief summary of what was covered during the introduction.
        """
        from agents.experience import PastExperienceAgent

        userdata = context.userdata
        if userdata.transition_triggered:
            return

        userdata.transition_triggered = True
        userdata.candidate_background_summary = (
            userdata.candidate_background_summary or introduction_summary
        )

        if self._timer is not None:
            self._timer.cancel()

        logger.info("Transitioning to experience stage: %s", introduction_summary)
        return PastExperienceAgent(chat_ctx=self.chat_ctx), "Transitioning to past experience discussion"
