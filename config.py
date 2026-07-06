import os

from dotenv import load_dotenv


load_dotenv()


BOT_TOKEN = os.getenv("BOT_TOKEN")
STUDENT_API_KEY = os.getenv("STUDENT_API_KEY")

STUDENT_API_URL = (
    "https://server.iac.ac.il/api/v1/studentapi/chat/completions"
)
TELEGRAM_API_BASE_URL = "https://api.telegram.org"

AI_MAX_COMPLETION_TOKENS = 2000
AI_REASONING_EFFORT = "minimal"
AI_VERBOSITY = "low"
AI_REQUEST_TIMEOUT_SECONDS = 60