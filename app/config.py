import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    BANK_MODE = os.getenv("BANK_MODE", "mock").lower()
    OBP_BASE_URL = os.getenv("OBP_BASE_URL", "https://apisandbox.openbankproject.com").rstrip("/")
    OBP_BANK_ID = os.getenv("OBP_BANK_ID", "")
    OBP_ACCOUNT_ID = os.getenv("OBP_ACCOUNT_ID", "")
    OBP_ACCOUNT_VIEW = os.getenv("OBP_ACCOUNT_VIEW", "owner")
    OBP_AGENT_VIEW = os.getenv("OBP_AGENT_VIEW", "_agent")
    OBP_CONSUMER_KEY = os.getenv("OBP_CONSUMER_KEY", "")
    OBP_MANAGER_USERNAME = os.getenv("OBP_MANAGER_USERNAME", "")
    OBP_MANAGER_PASSWORD = os.getenv("OBP_MANAGER_PASSWORD", "")
    OBP_AGENT_USERNAME = os.getenv("OBP_AGENT_USERNAME", "")
    OBP_AGENT_PASSWORD = os.getenv("OBP_AGENT_PASSWORD", "")

settings = Settings()
