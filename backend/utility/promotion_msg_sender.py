# THIS IS EXPENSIVE
# Keep messages to max 10-15 words
import sys

# For debugging
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from twilio.rest import Client

from config import config

ACCOUNT_SID = config.get("ACCOUNT_SID")
AUTH_TOKEN = config.get("AUTH_TOKEN")
TO_PHONE_NO = config.get("TO_PHONE_NO")
FROM_PHONE_NO = config.get("FROM_PHONE_NO")

client = Client(config.get("ACCOUNT_SID"), config.get("AUTH_TOKEN"))
message = client.messages.create(
    from_=FROM_PHONE_NO, body="This is a test", to=TO_PHONE_NO
)
print(message.sid)
