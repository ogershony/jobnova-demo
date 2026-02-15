# Job Source Agent

An LLM-powered agent that automatically discovers company career pages and open positions. It scrapes LinkedIn for job listings, then uses an AI-driven browser agent to navigate each company's website and extract career page URLs and specific job opening links.

## What It Does

1. **Scrapes LinkedIn** for recent job listings matching a search term and location
2. **Deduplicates** results to one listing per company
3. **Launches a browser agent** for each company that autonomously:
   - Visits the company's LinkedIn page to find their website
   - Navigates to the company website and locates the careers/jobs page
   - Finds a relevant job opening URL
4. **Outputs a CSV** with each company's career page URL and a job opening URL

## Requirements

- Python 3.11+
- An [OpenAI API key](https://platform.openai.com/api-keys)

## Installation

```bash
pip install -e .
```

Install Playwright's browser binaries:

```bash
playwright install chromium
```

Create a `.env` file in the project root:

```
OPENAI_API_KEY=sk-...
```

## Configuration

Edit `config.py` to adjust:

| Parameter | Default | Description |
|---|---|---|
| `SEARCH_TERM` | `"software engineer"` | LinkedIn job search query |
| `LOCATION` | `"San Francisco, CA"` | Geographic filter |
| `MAX_RESULTS` | `5` | Number of LinkedIn listings to scrape |
| `LLM_MODEL` | `"gpt-4o-mini"` | OpenAI model used by the agent |
| `AGENT_MAX_ITERATIONS` | `30` | Max steps the agent can take per company |
| `DELAY_BETWEEN_COMPANIES` | `5.0` | Seconds to wait between companies |

## Usage

```bash
python main.py
```

Results are written to `results.csv` with columns:

- `company_name`
- `career_page_url`
- `job_opening_url`

## Running Tests

```bash
pip install -e ".[dev]"
pytest
```

To skip live integration tests (which require API keys and network access):

```bash
pytest -m "not integration"
```

## Project Structure

```
job-source-agent/
├── main.py              # Entry point
├── config.py            # Configuration
├── models.py            # Data models
├── agent/
│   ├── browser_agent.py # LLM browser agent
│   └── prompts.py       # Agent system prompt
├── scraper/
│   └── linkedin.py      # LinkedIn scraper
└── tests/               # Test suite
```
