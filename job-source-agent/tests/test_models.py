import pytest
from pydantic import ValidationError

from models import AgentOutput, JobListing, JobSourceResult


def test_job_listing_creation(sample_job_listing):
    assert sample_job_listing.company_name == "Acme Corp"
    assert sample_job_listing.company_url == "https://acme.com"
    assert sample_job_listing.job_url == "https://linkedin.com/jobs/1"
    assert sample_job_listing.job_title == "Software Engineer"


def test_job_listing_with_none_url():
    listing = JobListing(
        company_name="Test Co",
        company_url=None,
        job_url="https://linkedin.com/jobs/99",
        job_title="Engineer",
    )
    assert listing.company_url is None


def test_job_source_result_creation(sample_job_source_result):
    assert sample_job_source_result.company_name == "Acme Corp"
    assert sample_job_source_result.career_page_url == "https://acme.com/careers"
    assert sample_job_source_result.job_opening_url == "https://acme.com/careers/swe-123"


def test_agent_output_valid(sample_agent_output):
    assert sample_agent_output.career_page_url == "https://acme.com/careers"
    assert sample_agent_output.job_opening_url == "https://acme.com/careers/swe-123"


def test_agent_output_missing_field():
    with pytest.raises(ValidationError):
        AgentOutput(career_page_url="https://acme.com/careers")
