from __future__ import annotations

import asyncio
import logging
from typing import TYPE_CHECKING, Awaitable, Callable

if TYPE_CHECKING:
    from livekit.agents import AgentSession

    from interview_state import InterviewState

logger = logging.getLogger("stage-timer")


class StageTimer:
    """Async fallback timer that triggers a callback after a timeout.

    Ensures workflow progression even if the LLM never calls the handoff tool.
    The transition_triggered flag on userdata prevents double-transitions.
    """

    def __init__(self, session: AgentSession[InterviewState], timeout: float) -> None:
        self._session = session
        self._timeout = timeout
        self._task: asyncio.Task | None = None

    def start(
        self,
        on_timeout: Callable[[], Awaitable[None]],
        *,
        is_transition: bool = True,
    ) -> None:
        """Start the fallback timer.

        Args:
            on_timeout: Async callback invoked when the timer fires.
                The callback is responsible for performing the transition
                (e.g. generate_reply + update_agent, or generate_reply + shutdown).
            is_transition: If True (default), sets transition_triggered on userdata
                and skips if already triggered. If False, fires the callback
                unconditionally without setting the flag (useful for nudge timers).
        """
        self._task = asyncio.create_task(self._run(on_timeout, is_transition))

    async def _run(
        self,
        on_timeout: Callable[[], Awaitable[None]],
        is_transition: bool,
    ) -> None:
        try:
            await asyncio.sleep(self._timeout)
        except asyncio.CancelledError:
            logger.info("Stage timer cancelled (normal handoff occurred)")
            return

        userdata: InterviewState = self._session.userdata
        if userdata.transition_triggered:
            logger.info("Stage timer fired but transition already triggered, skipping")
            return

        if is_transition:
            logger.info("Stage timer fired — triggering fallback transition")
            userdata.transition_triggered = True
        else:
            logger.info("Stage timer fired — nudge (non-transition)")

        await on_timeout()

    def cancel(self) -> None:
        if self._task is not None and not self._task.done():
            self._task.cancel()
            self._task = None
