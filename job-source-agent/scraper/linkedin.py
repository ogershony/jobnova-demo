import logging
from jobspy import scrape_jobs
from models import JobListing

logger = logging.getLogger(__name__)


def scrape_linkedin_jobs(
    search_term: str, location: str, max_results: int
) -> list[JobListing]:
    """Scrape LinkedIn via JobSpy and return deduplicated listings (one per company)."""
    logger.info(
        "Scraping LinkedIn for '%s' in '%s' (max %d results)",
        search_term,
        location,
        max_results,
    )

    df = scrape_jobs(
        site_name=["linkedin"],
        search_term=search_term,
        location=location,
        results_wanted=max_results,
        hours_old=72,
    )

    logger.info("JobSpy returned %d raw results", len(df))

    seen_companies: set[str] = set()
    listings: list[JobListing] = []

    for _, row in df.iterrows():
        company = str(row.get("company", "")).strip()
        if not company or company in seen_companies:
            continue

        company_url = row.get("company_url")
        if not company_url or str(company_url).strip() in ("", "nan", "None"):
            logger.debug("Skipping %s — no company_url", company)
            continue

        seen_companies.add(company)
        listings.append(
            JobListing(
                company_name=company,
                company_url=str(company_url).strip(),
                job_url=str(row.get("job_url", "")),
                job_title=str(row.get("title", "")),
            )
        )

    logger.info("Returning %d unique companies with URLs", len(listings))
    return listings
