from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from config import LLM_MAX_RETRIES
from models import AgentOutput, JobSourceResult


@pytest.fixture
def mock_agent_dependencies():
    """Set up all mocks needed for find_career_page_and_job."""
    # Mock browser objects
    mock_page = AsyncMock()
    mock_context = AsyncMock()
    mock_context.new_page.return_value = mock_page
    mock_browser = AsyncMock()
    mock_browser.new_context.return_value = mock_context

    mock_chromium = AsyncMock()
    mock_chromium.launch.return_value = mock_browser

    mock_playwright = AsyncMock()
    mock_playwright.chromium = mock_chromium

    # async context manager for async_playwright()
    mock_pw_cm = AsyncMock()
    mock_pw_cm.__aenter__.return_value = mock_playwright
    mock_pw_cm.__aexit__.return_value = None

    # Mock toolkit and tools
    mock_toolkit = MagicMock()
    mock_toolkit.get_tools.return_value = [MagicMock(name="click"), MagicMock(name="navigate")]

    # Mock agent result
    mock_final_message = MagicMock()
    mock_final_message.content = (
        "I found the careers page at https://acme.com/careers "
        "and a job at https://acme.com/careers/swe-123"
    )
    mock_agent = AsyncMock()
    mock_agent.ainvoke.return_value = {"messages": [mock_final_message]}

    # Mock structured output extractor
    mock_extractor = AsyncMock()
    mock_extractor.ainvoke.return_value = AgentOutput(
        career_page_url="https://acme.com/careers",
        job_opening_url="https://acme.com/careers/swe-123",
    )

    # Mock LLM
    mock_llm = MagicMock()
    mock_llm.with_structured_output.return_value = mock_extractor

    return {
        "mock_pw_cm": mock_pw_cm,
        "mock_browser": mock_browser,
        "mock_toolkit": mock_toolkit,
        "mock_agent": mock_agent,
        "mock_llm": mock_llm,
        "mock_extractor": mock_extractor,
    }


def _apply_patches(mocks):
    """Return a list of patch context managers for all agent dependencies."""
    return [
        patch("agent.browser_agent.async_playwright", return_value=mocks["mock_pw_cm"]),
        patch(
            "agent.browser_agent.PlayWrightBrowserToolkit.from_browser",
            return_value=mocks["mock_toolkit"],
        ),
        patch("agent.browser_agent.ChatOpenAI", return_value=mocks["mock_llm"]),
        patch(
            "agent.browser_agent.create_react_agent",
            return_value=mocks["mock_agent"],
        ),
    ]


async def _run_agent(mocks, company_name="Acme Corp", company_url="https://acme.com"):
    """Helper to run find_career_page_and_job with all patches applied."""
    patches = _apply_patches(mocks)
    for p in patches:
        p.start()
    try:
        from agent.browser_agent import find_career_page_and_job

        return await find_career_page_and_job(company_name, company_url)
    finally:
        for p in patches:
            p.stop()


async def test_find_career_page_and_job_success(mock_agent_dependencies):
    result = await _run_agent(mock_agent_dependencies)

    assert isinstance(result, JobSourceResult)
    assert result.company_name == "Acme Corp"
    assert result.career_page_url == "https://acme.com/careers"
    assert result.job_opening_url == "https://acme.com/careers/swe-123"


async def test_url_scheme_prepended(mock_agent_dependencies):
    patches = _apply_patches(mock_agent_dependencies)
    for p in patches:
        p.start()
    try:
        from agent.browser_agent import find_career_page_and_job

        result = await find_career_page_and_job("Acme Corp", "acme.com")

        # Verify the agent was invoked with a message containing https://
        call_args = mock_agent_dependencies["mock_agent"].ainvoke.call_args
        user_msg = call_args[0][0]["messages"][0]["content"]
        assert "https://acme.com" in user_msg
        assert "LinkedIn page" in user_msg
    finally:
        for p in patches:
            p.stop()


async def test_url_scheme_not_doubled(mock_agent_dependencies):
    patches = _apply_patches(mock_agent_dependencies)
    for p in patches:
        p.start()
    try:
        from agent.browser_agent import find_career_page_and_job

        result = await find_career_page_and_job("Acme Corp", "https://acme.com")

        call_args = mock_agent_dependencies["mock_agent"].ainvoke.call_args
        user_msg = call_args[0][0]["messages"][0]["content"]
        assert "https://https://" not in user_msg
        assert "https://acme.com" in user_msg
    finally:
        for p in patches:
            p.stop()


async def test_agent_result_to_structured_output(mock_agent_dependencies):
    await _run_agent(mock_agent_dependencies)

    # Verify LLM extractor was called with the agent's final message
    mock_agent_dependencies["mock_extractor"].ainvoke.assert_called_once()
    call_arg = mock_agent_dependencies["mock_extractor"].ainvoke.call_args[0][0]
    assert "https://acme.com/careers" in call_arg


async def test_browser_closed_after_success(mock_agent_dependencies):
    await _run_agent(mock_agent_dependencies)

    mock_agent_dependencies["mock_browser"].close.assert_called_once()


async def test_prompt_is_static_system_prompt(mock_agent_dependencies):
    patches = _apply_patches(mock_agent_dependencies)
    for p in patches:
        p.start()
    try:
        from agent.browser_agent import find_career_page_and_job

        await find_career_page_and_job("Acme Corp", "https://acme.com")

        # create_react_agent should have been called with the static system prompt
        from agent.browser_agent import create_react_agent
        from agent.prompts import CAREER_PAGE_SYSTEM_PROMPT

        call_kwargs = create_react_agent.call_args
        prompt_arg = call_kwargs[1].get("prompt") or call_kwargs[0][2] if len(call_kwargs[0]) > 2 else call_kwargs[1]["prompt"]
        assert prompt_arg == CAREER_PAGE_SYSTEM_PROMPT
        assert "LinkedIn" in prompt_arg
    finally:
        for p in patches:
            p.stop()


async def test_llm_has_rate_limiter_and_retries(mock_agent_dependencies):
    patches = _apply_patches(mock_agent_dependencies)
    for p in patches:
        p.start()
    try:
        from agent.browser_agent import find_career_page_and_job

        await find_career_page_and_job("Acme Corp", "https://acme.com")

        from agent.browser_agent import ChatOpenAI as MockedChatOpenAI

        call_kwargs = MockedChatOpenAI.call_args[1]
        assert call_kwargs["max_retries"] == LLM_MAX_RETRIES
        assert call_kwargs["rate_limiter"] is not None
    finally:
        for p in patches:
            p.stop()
