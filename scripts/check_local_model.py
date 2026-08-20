"""Check local model endpoint connectivity."""

import sys
from pathlib import Path
import httpx

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import get_settings


def main() -> None:
    settings = get_settings()

    if settings.LLM_PROVIDER == "mock":
        print("Using LLM_PROVIDER=mock. No external model server required.")
        print("System is ready for offline execution and tests.")
        return

    base_url = settings.LLM_BASE_URL.rstrip("/")
    # Check Ollama tags or OpenAI models endpoint
    check_url = f"{base_url}/models" if base_url.endswith("/v1") else f"{base_url}/api/tags"

    try:
        with httpx.Client(timeout=5.0) as client:
            headers = {}
            if settings.LLM_API_KEY:
                headers["Authorization"] = f"Bearer {settings.LLM_API_KEY}"
            resp = client.get(check_url, headers=headers)
            if resp.status_code == 200:
                print("Local model is reachable.")
                print(f"Provider: {settings.LLM_PROVIDER}")
                print(f"Base URL: {settings.LLM_BASE_URL}")
                print(f"Model: {settings.LLM_MODEL}")
            else:
                print(f"Server responded with status {resp.status_code}: {resp.text}")
    except Exception as e:
        print("Could not reach local model endpoint.")
        print(f"Error: {e}")
        print("\nPlease make sure Ollama is running:")
        print("  ollama serve")
        print(f"\nThen pull the model:")
        print(f"  ollama pull {settings.LLM_MODEL}")
        if settings.EMBEDDING_PROVIDER == "ollama":
            print(f"  ollama pull {settings.EMBEDDING_MODEL}")
        sys.exit(1)


if __name__ == "__main__":
    main()
