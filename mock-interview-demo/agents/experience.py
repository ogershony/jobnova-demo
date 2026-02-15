from __future__ import annotations

import asyncio
import logging
import time

from livekit.agents import Agent, RunContext, function_tool

from config import EXPERIENCE_TIMEOUT, EXPERIENCE_WRAPUP_NUDGE
from interview_state import InterviewStage, InterviewState
from stage_timer import StageTimer

logger = logging.getLogger("past-experience-agent")

INSTRUCTIONS = """\
You are an experienced, supportive technical interviewer conducting the past experience \
portion of a mock interview.

CONTEXT:
- This is stage 2 of 2 in the interview.
- The candidate has already introduced themselves in the previous stage. \
Review the conversation history to see what they shared.
- Do NOT repeat questions or topics already covered during the introduction.

YOUR TASK:
1. Briefly acknowledge what the candidate already shared (reference specifics from their introduction).
2. Ask about their most significant past work experience or project.
3. For each project discussed, probe with 2-3 follow-up questions about:
   - The challenges they faced
   - How they overcame those challenges
   - The outcomes and impact
   - Lessons learned
4. Discuss 1-2 projects total. After you have explored a project with follow-ups, \
call the record_project_discussion tool.
5. After recording 1-2 projects, wrap up the interview:
   a. Give encouraging feedback on their interview performance.
   b. Thank them warmly and say goodbye.
   c. Call end_session as the very last thing you do — AFTER you have already \
delivered your closing remarks. Do NOT speak after calling end_session.

STYLE:
- Be warm, professional, and encouraging.
- Ask one question at a time.
- Show genuine curiosity about their experiences.
- Keep your responses concise — this is a conversation, not a lecture.
"""


class PastExperienceAgent(Agent):
    def __init__(self, **kwargs) -> None:
        super().__init__(instructions=INSTRUCTIONS, **kwargs)
        self._timer: StageTimer | None = None
        self._nudge_timer: StageTimer | None = None

    async def on_enter(self) -> None:
        userdata: InterviewState = self.session.userdata
        userdata.current_stage = InterviewStage.PAST_EXPERIENCE
        userdata.stage_start_time = time.time()
        userdata.transition_triggered = False

        self._timer = StageTimer(self.session, EXPERIENCE_TIMEOUT)
        self._timer.start(self._on_timeout, is_transition=False)

        self._nudge_timer = StageTimer(self.session, EXPERIENCE_WRAPUP_NUDGE)
        self._nudge_timer.start(self._on_wrapup_nudge, is_transition=False)

        self.session.generate_reply(
            instructions="Transition smoothly into the past experience discussion. "
            "Briefly reference something the candidate mentioned during their introduction, "
            "then ask about their most significant work experience or project."
        )

    async def on_exit(self) -> None:
        if self._timer is not None:
            self._timer.cancel()
        if self._nudge_timer is not None:
            self._nudge_timer.cancel()

    async def _on_timeout(self) -> None:
        """Timer fallback — nudge agent to wrap up, with hard backup shutdown."""
        logger.info("Experience timer fired — wrapping up interview")
        self.session.generate_reply(
            instructions="Time is up. You must wrap up the interview now — "
            "finish responding to what the candidate just said, "
            "give brief encouraging feedback, thank them warmly, "
            "and say goodbye. Then call end_session."
        )
        # Hard backup: force shutdown if end_session isn't called within 30s
        await asyncio.sleep(30)
        userdata: InterviewState = self.session.userdata
        if not userdata.transition_triggered:
            logger.info("Hard shutdown — end_session was never called after timeout")
            userdata.current_stage = InterviewStage.COMPLETED
            self.session.shutdown()

    async def _on_wrapup_nudge(self) -> None:
        """Nudge timer — prompt the agent to start wrapping up."""
        logger.info("Wrap-up nudge fired — prompting agent to wrap up")
        self.session.generate_reply(
            instructions="You're running low on time. Start wrapping up — but finish responding to "
            "what the candidate just said first. Then give encouraging feedback, "
            "thank them, and say goodbye. Only call end_session AFTER you have fully "
            "delivered your closing remarks out loud."
        )

    @function_tool
    async def record_project_discussion(
        self,
        context: RunContext[InterviewState],
        project_name: str,
        challenges: str,
        outcomes: str,
    ):
        """Record details about a project the candidate discussed.

        Args:
            project_name: Name or brief description of the project.
            challenges: Key challenges the candidate described.
            outcomes: Outcomes and impact of the project.
        """
        userdata = context.userdata
        userdata.projects_discussed.append(project_name)
        logger.info(
            "Recorded project: %s (challenges: %s, outcomes: %s)",
            project_name,
            challenges,
            outcomes,
        )
        count = len(userdata.projects_discussed)
        if count >= 1:
            return (
                f"Project recorded ({count} so far). "
                "You've covered enough projects. Wrap up naturally: "
                "give the candidate encouraging feedback on their performance, "
                "thank them warmly, and say goodbye. "
                "Do NOT call end_session yet — deliver your closing remarks first."
            )
        return "Project recorded."

    @function_tool
    async def end_session(
        self,
        context: RunContext[InterviewState],
        experience_summary: str,
    ):
        """End the interview session.

        Call this AFTER you have already delivered your closing remarks
        (summary, feedback, thank-you, and goodbye). Do NOT speak after
        calling this tool.

        Args:
            experience_summary: Brief summary of the candidate's experience discussion.
        """
        userdata = context.userdata
        if userdata.transition_triggered:
            return

        userdata.transition_triggered = True
        userdata.experience_summary = experience_summary
        userdata.current_stage = InterviewStage.COMPLETED

        if self._timer is not None:
            self._timer.cancel()
        if self._nudge_timer is not None:
            self._nudge_timer.cancel()

        logger.info("Interview completed. Summary: %s", experience_summary)
        logger.info("Projects discussed: %s", userdata.projects_discussed)

        await asyncio.sleep(3)
        self.session.shutdown()
