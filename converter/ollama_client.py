"""Ollama API client for LLM interactions."""

import requests
import logging
import time
from typing import Dict, Any, Optional
from datetime import datetime


logger = logging.getLogger(__name__)


class OllamaClient:
    """Client for Ollama API communication with retry logic."""

    def __init__(
        self,
        url: str,
        model: str,
        temperature: float = 0.2,
        timeout: int = 120,
        max_retries: int = 3
    ):
        """Initialize Ollama client.

        Args:
            url: Ollama API endpoint (e.g., http://llm.iaaras.lan:11434/v1)
            model: Model name (e.g., gemma3:27b)
            temperature: Temperature for response generation (0.0-1.0)
            timeout: Request timeout in seconds
            max_retries: Maximum number of retry attempts (default: 3)
        """
        self.url = url.rstrip('/')
        self.model = model
        self.temperature = temperature
        self.timeout = timeout
        self.max_retries = max_retries
        self.request_count = 0
        self.total_tokens = 0
        self.failed_requests = 0

    def generate(self, prompt: str, system: Optional[str] = None) -> Dict[str, Any]:
        """Send a generation request to Ollama with retry logic.

        Uses exponential backoff (1s, 2s, 4s) for transient failures.

        Args:
            prompt: The prompt text
            system: Optional system prompt for context

        Returns:
            Dictionary with 'response' and metadata

        Raises:
            requests.RequestException: If all retries fail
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

        last_exception = None

        for attempt in range(self.max_retries):
            try:
                logger.info(f"Calling Ollama API (attempt {attempt + 1}/{self.max_retries}, model: {self.model})")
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

                logger.debug(f"✓ API call successful (tokens: {result.get('usage', {}).get('total_tokens', 0)})")

                return {
                    "response": result['choices'][0]['message']['content'],
                    "model": self.model,
                    "tokens": result.get('usage', {}).get('total_tokens', 0),
                    "timestamp": datetime.now().isoformat()
                }

            except requests.exceptions.Timeout as e:
                last_exception = e
                logger.warning(f"Request timeout after {self.timeout}s (attempt {attempt + 1}/{self.max_retries})")
                if attempt < self.max_retries - 1:
                    wait_time = 2 ** attempt  # Exponential backoff: 1s, 2s, 4s
                    logger.info(f"Retrying in {wait_time}s...")
                    time.sleep(wait_time)

            except requests.exceptions.ConnectionError as e:
                last_exception = e
                logger.warning(f"Connection error (attempt {attempt + 1}/{self.max_retries}): {e}")
                if attempt < self.max_retries - 1:
                    wait_time = 2 ** attempt
                    logger.info(f"Retrying in {wait_time}s...")
                    time.sleep(wait_time)

            except requests.exceptions.RequestException as e:
                last_exception = e
                logger.error(f"Request failed (attempt {attempt + 1}/{self.max_retries}): {e}")
                if attempt < self.max_retries - 1:
                    wait_time = 2 ** attempt
                    logger.info(f"Retrying in {wait_time}s...")
                    time.sleep(wait_time)

            except (KeyError, ValueError) as e:
                last_exception = e
                logger.error(f"Malformed response: {e}")
                raise ValueError(f"Invalid API response: {e}")

        # All retries failed
        self.failed_requests += 1
        logger.error(f"All {self.max_retries} attempts failed")
        raise last_exception or RuntimeError("Unknown error after all retries")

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
