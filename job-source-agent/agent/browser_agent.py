import logging
from playwright.async_api import async_playwright
from langchain_openai import ChatOpenAI
from langchain_core.rate_limiters import InMemoryRateLimiter
from langchain_community.agent_toolkits import PlayWrightBrowserToolkit
from langchain_community.tools.playwright.utils import create_async_playwright_browser
from langgraph.prebuilt import create_react_agent

from config import (
    OPENAI_API_KEY, LLM_MODEL, AGENT_MAX_ITERATIONS,
    LLM_MAX_RETRIES, LLM_RATE_LIMIT_RPS, LLM_RATE_LIMIT_BUCKET_SIZE,
)
from models import AgentOutput, JobSourceResult
from agent.prompts import CAREER_PAGE_SYSTEM_PROMPT

logger = logging.getLogger(__name__)

_rate_limiter = InMemoryRateLimiter(
    requests_per_second=LLM_RATE_LIMIT_RPS,
    check_every_n_seconds=0.1,
    max_bucket_size=LLM_RATE_LIMIT_BUCKET_SIZE,
)


async def find_career_page_and_job(
    company_name: str, company_url: str
) -> JobSourceResult:
    """Use an LLM-powered browser agent to find a company's career page and one job opening."""
    logger.info("Starting agent for %s (%s)", company_name, company_url)

    # Ensure URL has a scheme
    if not company_url.startswith(("http://", "https://")):
        company_url = f"https://{company_url}"

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        page = await context.new_page()

        # Create toolkit from the async browser
        toolkit = PlayWrightBrowserToolkit.from_browser(async_browser=browser)
        tools = toolkit.get_tools()

        llm = ChatOpenAI(
            model=LLM_MODEL,
            api_key=OPENAI_API_KEY,
            temperature=0,
            max_retries=LLM_MAX_RETRIES,
            rate_limiter=_rate_limiter,
        )

        agent = create_react_agent(
            model=llm,
            tools=tools,
            prompt=CAREER_PAGE_SYSTEM_PROMPT,
        )

        user_message = (
            f"Find the careers page and one open job position for {company_name}. "
            f"Start by navigating to their LinkedIn page: {company_url}"
        )

        result = await agent.ainvoke(
            {"messages": [{"role": "user", "content": user_message}]},
            config={"recursion_limit": AGENT_MAX_ITERATIONS},
        )

        # Extract the final response from the agent
        final_message = result["messages"][-1].content

        # Use LLM with structured output to parse URLs from the agent's response
        extractor = llm.with_structured_output(AgentOutput)
        parsed = await extractor.ainvoke(
            f"Extract the career page URL and job opening URL from this text:\n\n{final_message}"
        )

        await browser.close()

    logger.info(
        "Agent found for %s: career=%s, job=%s",
        company_name,
        parsed.career_page_url,
        parsed.job_opening_url,
    )

    return JobSourceResult(
        company_name=company_name,
        career_page_url=parsed.career_page_url,
        job_opening_url=parsed.job_opening_url,
    )
