import os

from dotenv import dotenv_values, load_dotenv

# Load .env into process env without overriding variables already exported in shell.
load_dotenv(".env", override=False)

# Allow runtime env vars (e.g., $env:DATABASE_URL) to take precedence over .env values.
config = {**dotenv_values(".env"), **os.environ}
