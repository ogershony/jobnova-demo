import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# LinkedIn scraping parameters
SEARCH_TERM = "software engineer"
LOCATION = "San Francisco, CA"
MAX_RESULTS = 5

# Agent parameters
LLM_MODEL = "gpt-4o-mini"
AGENT_MAX_ITERATIONS = 30

# Rate limiting & retry parameters
LLM_MAX_RETRIES = 5                    # Retries on 429/5xx (default is 2)
LLM_RATE_LIMIT_RPS = 0.33             # Max requests/sec (1 call every ~3s)
LLM_RATE_LIMIT_BUCKET_SIZE = 1.0      # No bursting — strict steady rate
DELAY_BETWEEN_COMPANIES = 5.0         # Seconds between companies
