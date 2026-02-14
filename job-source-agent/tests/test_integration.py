import pytest

from models import JobListing, JobSourceResult


@pytest.mark.integration
def test_scrape_linkedin_live():
    from scraper.linkedin import scrape_linkedin_jobs

    results = scrape_linkedin_jobs("software engineer", "San Francisco, CA", 5)

    assert isinstance(results, list)
    assert len(results) > 0
    for listing in results:
        assert isinstance(listing, JobListing)
        assert listing.company_name
        assert listing.company_url
        assert listing.company_url.startswith("http")


@pytest.mark.integration
async def test_agent_with_known_company():
    from agent.browser_agent import find_career_page_and_job

    result = await find_career_page_and_job("Stripe", "https://stripe.com")

    assert isinstance(result, JobSourceResult)
    assert result.career_page_url.startswith("http")
    assert result.job_opening_url.startswith("http")
