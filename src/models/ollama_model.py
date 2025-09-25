import json
import logging

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

logger = logging.getLogger(__name__)


class OllamaModel:
    """Client for calling a local Ollama server with sensible defaults.

    Adds a requests.Session with retry/backoff, a request timeout, and
    robust handling of streamed, newline-delimited JSON from the server.
    """

    def __init__(
        self,
        model_name: str,
        host: str = "http://localhost:11434",
        timeout: float = 30.0,
        max_retries: int = 3,
        backoff_factor: float = 0.5,
    ) -> None:
        self.model_name = model_name
        self.host = host
        self.timeout = timeout

        # session with retries to handle transient network/server issues
        self.session = requests.Session()
        retry_strategy = Retry(
            total=max_retries,
            backoff_factor=backoff_factor,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "OPTIONS", "POST"],
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

    def generate(self, prompt: str, stream: bool = True) -> str:
        """Generate text from the Ollama model.

        Parameters:
        - prompt: the prompt to send
        - stream: whether to read streaming lines (default True)

        Returns the concatenated response text.
        Raises requests.RequestException on network errors after retries.
        """
        try:
            resp = self.session.post(
                f"{self.host}/api/generate",
                json={"model": self.model_name, "prompt": prompt},
                stream=stream,
                timeout=self.timeout,
            )
            resp.raise_for_status()
        except requests.RequestException:
            logger.exception(
                "Failed to call Ollama /api/generate for model %s",
                self.model_name,
            )
            raise

        output = ""

        if stream:
            # iter_lines(decode_unicode=True) returns str when available
            for raw in resp.iter_lines(decode_unicode=True):
                if not raw:
                    continue
                try:
                    # raw may already be a str depending on requests version
                    line = raw if isinstance(raw, str) else raw.decode("utf-8")
                    data = json.loads(line)
                except json.JSONDecodeError:
                    logger.warning(
                        "Skipping malformed JSON from Ollama: %r",
                        raw,
                    )
                    continue
                # support a few common field names for streamed content
                chunk = data.get("response") or data.get("text") or data.get("output") or ""
                output += chunk
            return output
        else:
            # Non-streaming: try JSON, else return raw body
            try:
                data = resp.json()
                return data.get("response", "")
            except ValueError:
                logger.warning(
                    "Non-streaming Ollama response not JSON; returning raw body",
                )
                return resp.text
