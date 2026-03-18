import os
from dotenv import load_dotenv


def load_api():
    load_dotenv(override=True)
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        print("No OpenAI key exists")
    elif api_key.strip() != api_key:
        print("Check API key for correctness")
    else:
        print("OpenAI key loaded successfully")

    return api_key