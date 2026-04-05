import os
from dotenv import dotenv_values

# Load from .env file
_env_config = dotenv_values(".env")

# Create a config dict that prioritizes environment variables over .env file
config = {}
for key in _env_config.keys():
    config[key] = os.environ.get(key, _env_config[key])

# Also ensure common test variables are included from environment
for env_var in ["DATABASE_URL", "JWT_SECRET_KEY"]:
    if env_var in os.environ and env_var not in config:
        config[env_var] = os.environ[env_var]