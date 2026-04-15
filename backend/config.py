import os

from dotenv import dotenv_values, load_dotenv

# Load .env into process env without overriding variables already exported in shell.
load_dotenv(".env", override=False)

# Allow runtime env vars (e.g., $env:DATABASE_URL) to take precedence over .env values.
file_config = {k: v for k, v in dotenv_values(".env").items() if v not in (None, "")}
env_config = {k: v for k, v in os.environ.items() if v not in (None, "")}
config = {**file_config, **env_config}
