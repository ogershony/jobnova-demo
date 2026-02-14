import asyncio
import csv
import logging
import sys
from pathlib import Path

from config import SEARCH_TERM, LOCATION, MAX_RESULTS, DELAY_BETWEEN_COMPANIES
from scraper.linkedin import scrape_linkedin_jobs
from agent.browser_agent import find_career_page_and_job

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

OUTPUT_CSV = Path("results.csv")


async def main():
    listings = scrape_linkedin_jobs(SEARCH_TERM, LOCATION, MAX_RESULTS)

    if not listings:
        logger.warning("No listings with company URLs found. Exiting.")
        sys.exit(0)

    results: list[dict[str, str]] = []

    for i, listing in enumerate(listings):
        try:
            result = await find_career_page_and_job(
                listing.company_name, listing.company_url
            )
            results.append({
                "company_name": result.company_name,
                "career_page_url": result.career_page_url,
                "job_opening_url": result.job_opening_url,
            })
        except Exception:
            logger.exception("Failed to process %s", listing.company_name)

        if i < len(listings) - 1:
            logger.info("Waiting %.1fs before next company...", DELAY_BETWEEN_COMPANIES)
            await asyncio.sleep(DELAY_BETWEEN_COMPANIES)

    if results:
        with open(OUTPUT_CSV, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["company_name", "career_page_url", "job_opening_url"])
            writer.writeheader()
            writer.writerows(results)
        logger.info("Results written to %s (%d rows)", OUTPUT_CSV, len(results))


if __name__ == "__main__":
    asyncio.run(main())
