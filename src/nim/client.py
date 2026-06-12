"""
FiscalPulse - NIM API Client
Base wrapper around the NVIDIA NIM Chat API.
"""

import json
import time
from typing import List, Dict, Optional, Union, Any
import requests
from config.settings import config


class NIMError(Exception):
    """Custom exception for NIM API errors."""
    pass


class NIMClient:
    """
    Unified wrapper for NVIDIA NIM API requests.
    Handles auth, retries, and basic error recovery.
    """

    TIMEOUT = 60
    MAX_RETRIES = 3
    BASE_DELAY = 2.0  # starting backoff for 429s

    def __init__(self, base_url: Optional[str] = None, api_key: Optional[str] = None):
        self.base_url = (base_url or config.NIM_BASE_URL).rstrip("/")
        self.api_key = api_key or config.NIM_API_KEY
        if not self.api_key:
            raise NIMError("NIM_API_KEY is not set in environment or config.")
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    # ------------------------------------------------------------------ #
    # Public helpers
    # ------------------------------------------------------------------ #

    def chat(
        self,
        model: str,
        messages: List[Dict[str, str]],
        /,
        *,
        temperature: float = 0.15,
        max_tokens: int = 2048,
        response_format: Optional[Dict[str, str]] = None,
    ) -> str:
        """
        Send a /chat/completions request.

        Parameters
        ----------
        model : str
            Fully-qualified model name, e.g. ``meta/llama-3.1-8b-instruct``.
        messages : list of dicts
            Standard OpenAI-format message list.
        temperature : float, optional
            Sampling temperature (default 0.15).
        max_tokens : int, optional
            Max output tokens (default 2048).
        response_format : dict, optional
            e.g. ``{"type": "json_object"}`` for structured responses.

        Returns
        -------
        str
            The model's generated text.
        """
        payload: Dict[str, Any] = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        if response_format is not None:
            payload["response_format"] = response_format

        last_exception: Optional[Exception] = None
        for attempt in range(1, self.MAX_RETRIES + 1):
            try:
                resp = requests.post(
                    f"{self.base_url}/chat/completions",
                    headers=self.headers,
                    json=payload,
                    timeout=self.TIMEOUT,
                )
                resp.raise_for_status()
                data = resp.json()
                choices = data.get("choices", [])
                if not choices:
                    raise NIMError("No choices returned by NIM API.")
                return choices[0].get("message", {}).get("content", "")
            except requests.exceptions.HTTPError as exc:
                last_exception = exc
                if attempt < self.MAX_RETRIES:
                    # Rate-limited (429) -> respect Retry-After or longer sleep
                    if exc.response is not None and exc.response.status_code == 429:
                        retry_after = exc.response.headers.get("Retry-After")
                        if retry_after:
                            wait = int(retry_after)
                        else:
                            wait = int(self.BASE_DELAY * (2 ** attempt))
                        print(f"[NIMClient] Rate limited (429). Waiting {wait}s before retry {attempt + 1}/{self.MAX_RETRIES}...")
                        time.sleep(wait)
                    else:
                        time.sleep(self.BASE_DELAY ** attempt)
                    continue
                raise NIMError(f"NIM API error after {self.MAX_RETRIES} retries: {exc}") from exc
            except Exception as exc:
                last_exception = exc
                if attempt < self.MAX_RETRIES:
                    time.sleep(1.5 ** attempt)
                    continue
                raise
        # Should never hit, but satisfy type checker
        raise last_exception  # type: ignore

    def structured(
        self,
        model: str,
        messages: List[Dict[str, str]],
        /,
        *,
        temperature: float = 0.15,
        max_tokens: int = 2048,
    ) -> Dict[str, Any]:
        """
        Convenience helper that *forces* a JSON response and parses it.
        """
        raw = self.chat(
            model,
            messages,
            temperature=temperature,
            max_tokens=max_tokens,
            response_format={"type": "json_object"},
        )
        try:
            return json.loads(raw)  # type: ignore[return-value]
        except json.JSONDecodeError as exc:
            raise NIMError(f"Model did not return valid JSON. Raw:\n{raw}") from exc
