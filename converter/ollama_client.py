"""Ollama API client for LLM interactions."""

import requests
import logging
from typing import Dict, Any, Optional
from datetime import datetime


logger = logging.getLogger(__name__)


class OllamaClient:
    """Client for Ollama API communication."""

    def __init__(self, url: str, model: str, temperature: float = 0.2, timeout: int = 30):
        """Initialize Ollama client.

        Args:
            url: Ollama API endpoint (e.g., http://llm.iaaras.lan:11434/v1)
            model: Model name (e.g., gemma3:27b)
            temperature: Temperature for response generation (0.0-1.0)
            timeout: Request timeout in seconds
        """
        self.url = url.rstrip('/')
        self.model = model
        self.temperature = temperature
        self.timeout = timeout
        self.request_count = 0
        self.total_tokens = 0

    def generate(self, prompt: str, system: Optional[str] = None) -> Dict[str, Any]:
        """Send a generation request to Ollama.

        Args:
            prompt: The prompt text
            system: Optional system prompt for context

        Returns:
            Dictionary with 'response' and metadata

        Raises:
            requests.RequestException: If API call fails
            ValueError: If response is malformed
        """
        messages = []

        if system:
            messages.append({"role": "system", "content": system})

        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": self.temperature,
            "stream": False,
        }

        try:
            logger.info(f"Calling Ollama API (model: {self.model})")
            response = requests.post(
                f"{self.url}/chat/completions",
                json=payload,
                timeout=self.timeout
            )
            response.raise_for_status()

            result = response.json()

            # Update statistics
            self.request_count += 1
            if 'usage' in result:
                self.total_tokens += result['usage'].get('total_tokens', 0)

            return {
                "response": result['choices'][0]['message']['content'],
                "model": self.model,
                "tokens": result.get('usage', {}).get('total_tokens', 0),
                "timestamp": datetime.now().isoformat()
            }

        except requests.exceptions.Timeout:
            logger.error(f"Request timeout after {self.timeout}s")
            raise
        except requests.exceptions.ConnectionError as e:
            logger.error(f"Connection error: {e}")
            raise
        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed: {e}")
            raise
        except (KeyError, ValueError) as e:
            logger.error(f"Malformed response: {e}")
            raise ValueError(f"Invalid API response: {e}")

    def health_check(self) -> bool:
        """Check if Ollama API is reachable.

        Returns:
            True if API is reachable, False otherwise
        """
        try:
            response = requests.get(f"{self.url.rsplit('/', 1)[0]}/api/tags", timeout=5)
            return response.status_code == 200
        except Exception as e:
            logger.warning(f"Health check failed: {e}")
            return False

    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about API usage.

        Returns:
            Dictionary with request count and token usage
        """
        return {
            "requests": self.request_count,
            "total_tokens": self.total_tokens,
            "avg_tokens_per_request": (
                self.total_tokens // self.request_count
                if self.request_count > 0
                else 0
            )
        }
