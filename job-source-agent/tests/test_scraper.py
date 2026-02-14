from unittest.mock import patch

import pandas as pd

from scraper.linkedin import scrape_linkedin_jobs


@patch("scraper.linkedin.scrape_jobs")
def test_scrape_returns_job_listings(mock_scrape, sample_dataframe):
    mock_scrape.return_value = sample_dataframe

    results = scrape_linkedin_jobs("engineer", "NYC", 10)

    # Only Acme Corp and Globex Inc should pass (NoUrl filtered, dup skipped, empty name skipped)
    assert len(results) == 2
    assert results[0].company_name == "Acme Corp"
    assert results[1].company_name == "Globex Inc"


@patch("scraper.linkedin.scrape_jobs")
def test_scrape_deduplicates_companies(mock_scrape):
    df = pd.DataFrame(
        [
            {
                "company": "DupeCo",
                "company_url": "https://dupe.com",
                "job_url": "https://linkedin.com/jobs/1",
                "title": "Role A",
            },
            {
                "company": "DupeCo",
                "company_url": "https://dupe.com",
                "job_url": "https://linkedin.com/jobs/2",
                "title": "Role B",
            },
        ]
    )
    mock_scrape.return_value = df

    results = scrape_linkedin_jobs("engineer", "NYC", 10)

    assert len(results) == 1
    assert results[0].company_name == "DupeCo"


@patch("scraper.linkedin.scrape_jobs")
def test_scrape_skips_missing_company_url(mock_scrape):
    df = pd.DataFrame(
        [
            {
                "company": "NoUrl",
                "company_url": None,
                "job_url": "https://linkedin.com/jobs/1",
                "title": "Role",
            },
            {
                "company": "NanUrl",
                "company_url": "nan",
                "job_url": "https://linkedin.com/jobs/2",
                "title": "Role",
            },
            {
                "company": "EmptyUrl",
                "company_url": "",
                "job_url": "https://linkedin.com/jobs/3",
                "title": "Role",
            },
        ]
    )
    mock_scrape.return_value = df

    results = scrape_linkedin_jobs("engineer", "NYC", 10)

    assert len(results) == 0


@patch("scraper.linkedin.scrape_jobs")
def test_scrape_skips_empty_company_name(mock_scrape):
    df = pd.DataFrame(
        [
            {
                "company": "",
                "company_url": "https://empty.com",
                "job_url": "https://linkedin.com/jobs/1",
                "title": "Role",
            },
        ]
    )
    mock_scrape.return_value = df

    results = scrape_linkedin_jobs("engineer", "NYC", 10)

    assert len(results) == 0


@patch("scraper.linkedin.scrape_jobs")
def test_scrape_empty_results(mock_scrape):
    mock_scrape.return_value = pd.DataFrame(
        columns=["company", "company_url", "job_url", "title"]
    )

    results = scrape_linkedin_jobs("engineer", "NYC", 10)

    assert results == []


@patch("scraper.linkedin.scrape_jobs")
def test_scrape_strips_whitespace(mock_scrape):
    df = pd.DataFrame(
        [
            {
                "company": "  SpaceCo  ",
                "company_url": "  https://space.com  ",
                "job_url": "https://linkedin.com/jobs/1",
                "title": "Role",
            },
        ]
    )
    mock_scrape.return_value = df

    results = scrape_linkedin_jobs("engineer", "NYC", 10)

    assert results[0].company_name == "SpaceCo"
    assert results[0].company_url == "https://space.com"


@patch("scraper.linkedin.scrape_jobs")
def test_scrape_passes_correct_params(mock_scrape):
    mock_scrape.return_value = pd.DataFrame(
        columns=["company", "company_url", "job_url", "title"]
    )

    scrape_linkedin_jobs("data scientist", "London", 20)

    mock_scrape.assert_called_once_with(
        site_name=["linkedin"],
        search_term="data scientist",
        location="London",
        results_wanted=20,
        hours_old=72,
    )
