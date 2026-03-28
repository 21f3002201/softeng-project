import os

from dotenv import dotenv_values

config = dotenv_values(".env")

# Environment variables override .env values for easier local/dev setups.
for key in (
    "DATABASE_URL",
    "SECRET_KEY",
    "JWT_ALGORITHM",
    "ACCESS_TOKEN_EXPIRE_MINUTES",
):
    if os.getenv(key):
        config[key] = os.getenv(key)
