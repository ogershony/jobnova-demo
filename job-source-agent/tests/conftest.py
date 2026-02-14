import pandas as pd
import pytest

from models import AgentOutput, JobListing, JobSourceResult


@pytest.fixture
def sample_dataframe():
    """DataFrame mimicking JobSpy output: 2 valid, 1 missing company_url,
    1 duplicate company, 1 empty company name."""
    return pd.DataFrame(
        [
            {
                "company": "Acme Corp",
                "company_url": "https://acme.com",
                "job_url": "https://linkedin.com/jobs/1",
                "title": "Software Engineer",
            },
            {
                "company": "Globex Inc",
                "company_url": "https://globex.com",
                "job_url": "https://linkedin.com/jobs/2",
                "title": "Backend Developer",
            },
            {
                "company": "NoUrl LLC",
                "company_url": None,
                "job_url": "https://linkedin.com/jobs/3",
                "title": "Frontend Developer",
            },
            {
                "company": "Acme Corp",
                "company_url": "https://acme.com",
                "job_url": "https://linkedin.com/jobs/4",
                "title": "Senior Engineer",
            },
            {
                "company": "",
                "company_url": "https://empty.com",
                "job_url": "https://linkedin.com/jobs/5",
                "title": "Designer",
            },
        ]
    )


@pytest.fixture
def sample_job_listing():
    return JobListing(
        company_name="Acme Corp",
        company_url="https://acme.com",
        job_url="https://linkedin.com/jobs/1",
        job_title="Software Engineer",
    )


@pytest.fixture
def sample_job_listings():
    return [
        JobListing(
            company_name="Acme Corp",
            company_url="https://acme.com",
            job_url="https://linkedin.com/jobs/1",
            job_title="Software Engineer",
        ),
        JobListing(
            company_name="Globex Inc",
            company_url="https://globex.com",
            job_url="https://linkedin.com/jobs/2",
            job_title="Backend Developer",
        ),
    ]


@pytest.fixture
def sample_agent_output():
    return AgentOutput(
        career_page_url="https://acme.com/careers",
        job_opening_url="https://acme.com/careers/swe-123",
    )


@pytest.fixture
def sample_job_source_result():
    return JobSourceResult(
        company_name="Acme Corp",
        career_page_url="https://acme.com/careers",
        job_opening_url="https://acme.com/careers/swe-123",
    )
