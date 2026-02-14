from dataclasses import dataclass
from pydantic import BaseModel, Field


@dataclass
class JobListing:
    company_name: str
    company_url: str | None
    job_url: str
    job_title: str


@dataclass
class JobSourceResult:
    company_name: str
    career_page_url: str
    job_opening_url: str


class AgentOutput(BaseModel):
    """Structured output from the web agent."""
    career_page_url: str = Field(description="The URL of the company's careers/jobs page")
    job_opening_url: str = Field(description="The URL of a specific open job position")
