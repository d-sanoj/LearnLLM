import os
from dotenv import load_dotenv

def load_api():
    load_dotenv(override=True)
    api_key = os.getenv("OPENAI_API_KEY")
    api_key_ollama = os.getenv("OLLAMA_API_KEY")

    if api_key:
        if api_key.strip() != api_key:
            print("Warning: OpenAI API key has leading/trailing whitespace")
        else:
            print('OpenAI key loaded successfully')
    else:
        print('No OpenAI key found')
    
    # Handle Ollama Key
    if api_key_ollama:
        if api_key_ollama.strip() != api_key_ollama:
            print("Warning: Ollama key has leading/trailing whitespace")
        else:
            print('Ollama cloud key loaded successfully')
    else:
        print('No Ollama cloud key found')
        
    return api_key, api_key_ollama