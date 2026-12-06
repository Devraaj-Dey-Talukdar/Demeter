"""Local Ollama integration. Called by the monitor's background worker."""
import requests

from .config import OLLAMA_URL, OLLAMA_MODEL, OLLAMA_TIMEOUT


def call_ai(prompt):
    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.1,
                    "num_predict": 300,
                },
            },
            timeout=OLLAMA_TIMEOUT,
        )
        response.raise_for_status()
        result = response.json()
        answer = result.get("response", "")
        if not isinstance(answer, str) or not answer.strip():
            return "[ERROR] Ollama returned an empty response."
        return answer.strip()
    except requests.exceptions.ConnectionError:
        return "[ERROR] Ollama is not running. Start Ollama first."
    except requests.exceptions.Timeout:
        return "[ERROR] Ollama request timed out."
    except requests.exceptions.HTTPError as exc:
        return f"[ERROR] Ollama returned HTTP error: {exc}"
    except ValueError:
        return "[ERROR] Ollama returned invalid JSON."
    except Exception as exc:
        return f"[ERROR] AI request failed: {exc}"
