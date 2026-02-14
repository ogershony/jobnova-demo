import csv
from unittest.mock import AsyncMock, call, patch

import pytest

from config import DELAY_BETWEEN_COMPANIES
from models import JobListing, JobSourceResult


@patch("main.find_career_page_and_job", new_callable=AsyncMock)
@patch("main.scrape_linkedin_jobs")
async def test_main_happy_path(mock_scrape, mock_agent, tmp_path):
    mock_scrape.return_value = [
        JobListing("Acme Corp", "https://acme.com", "https://linkedin.com/jobs/1", "SWE"),
    ]
    mock_agent.return_value = JobSourceResult(
        company_name="Acme Corp",
        career_page_url="https://acme.com/careers",
        job_opening_url="https://acme.com/careers/swe-123",
    )

    import main
    main.OUTPUT_CSV = tmp_path / "results.csv"

    await main.main()

    rows = list(csv.DictReader(open(main.OUTPUT_CSV)))
    assert len(rows) == 1
    assert rows[0]["company_name"] == "Acme Corp"
    assert rows[0]["career_page_url"] == "https://acme.com/careers"
    assert rows[0]["job_opening_url"] == "https://acme.com/careers/swe-123"


@patch("main.find_career_page_and_job", new_callable=AsyncMock)
@patch("main.scrape_linkedin_jobs")
async def test_main_no_listings_exits(mock_scrape, mock_agent):
    mock_scrape.return_value = []

    from main import main

    with pytest.raises(SystemExit) as exc_info:
        await main()

    assert exc_info.value.code == 0
    mock_agent.assert_not_called()


@patch("main.asyncio.sleep", new_callable=AsyncMock)
@patch("main.find_career_page_and_job", new_callable=AsyncMock)
@patch("main.scrape_linkedin_jobs")
async def test_main_agent_exception_continues(mock_scrape, mock_agent, mock_sleep, tmp_path):
    mock_scrape.return_value = [
        JobListing("FailCo", "https://fail.com", "https://linkedin.com/jobs/1", "SWE"),
        JobListing("GoodCo", "https://good.com", "https://linkedin.com/jobs/2", "SWE"),
    ]
    mock_agent.side_effect = [
        RuntimeError("Browser crashed"),
        JobSourceResult(
            company_name="GoodCo",
            career_page_url="https://good.com/careers",
            job_opening_url="https://good.com/careers/job-1",
        ),
    ]

    import main
    main.OUTPUT_CSV = tmp_path / "results.csv"

    await main.main()

    rows = list(csv.DictReader(open(main.OUTPUT_CSV)))
    assert len(rows) == 1
    assert rows[0]["company_name"] == "GoodCo"


@patch("main.find_career_page_and_job", new_callable=AsyncMock)
@patch("main.scrape_linkedin_jobs")
async def test_main_output_format(mock_scrape, mock_agent, tmp_path):
    mock_scrape.return_value = [
        JobListing("Acme Corp", "https://acme.com", "https://linkedin.com/jobs/1", "SWE"),
    ]
    mock_agent.return_value = JobSourceResult(
        company_name="Acme Corp",
        career_page_url="https://acme.com/careers",
        job_opening_url="https://acme.com/careers/swe-123",
    )

    import main
    main.OUTPUT_CSV = tmp_path / "results.csv"

    await main.main()

    # Verify CSV structure
    with open(main.OUTPUT_CSV) as f:
        reader = csv.reader(f)
        header = next(reader)
        assert header == ["company_name", "career_page_url", "job_opening_url"]

        data = next(reader)
        assert data == ["Acme Corp", "https://acme.com/careers", "https://acme.com/careers/swe-123"]


@patch("main.asyncio.sleep", new_callable=AsyncMock)
@patch("main.find_career_page_and_job", new_callable=AsyncMock)
@patch("main.scrape_linkedin_jobs")
async def test_main_delays_between_companies_not_after_last(mock_scrape, mock_agent, mock_sleep, tmp_path):
    mock_scrape.return_value = [
        JobListing("A", "https://a.com", "https://linkedin.com/jobs/1", "SWE"),
        JobListing("B", "https://b.com", "https://linkedin.com/jobs/2", "SWE"),
        JobListing("C", "https://c.com", "https://linkedin.com/jobs/3", "SWE"),
    ]
    mock_agent.side_effect = [
        JobSourceResult(company_name="A", career_page_url="https://a.com/c", job_opening_url="https://a.com/j"),
        JobSourceResult(company_name="B", career_page_url="https://b.com/c", job_opening_url="https://b.com/j"),
        JobSourceResult(company_name="C", career_page_url="https://c.com/c", job_opening_url="https://c.com/j"),
    ]

    import main
    main.OUTPUT_CSV = tmp_path / "results.csv"

    await main.main()

    # Sleep should be called between companies but not after the last one
    assert mock_sleep.call_count == 2
    mock_sleep.assert_has_calls([
        call(DELAY_BETWEEN_COMPANIES),
        call(DELAY_BETWEEN_COMPANIES),
    ])
