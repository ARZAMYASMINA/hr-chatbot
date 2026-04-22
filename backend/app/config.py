import os
from dotenv import load_dotenv

# Loads variables from .env into your system environment
load_dotenv()

def get_openai_key() -> str:
    """
    Reads OPENAI_API_KEY from environment.
    Raises a clear error if it's missing.
    """
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        raise RuntimeError(
            "OPENAI_API_KEY not found. Add it to your .env file like:\n"
            "OPENAI_API_KEY=sk-xxxx"
        )
    return key
