"""HTTP client for communicating with the Open Library API."""

import asyncio
import os
from typing import Any

import httpx2

# --- API Configuration ---

BASE_URL = "https://openlibrary.org"

# Read the contact email from an environment variable
# instead of storing personal information in the source code.
CONTACT_EMAIL = os.getenv("OPEN_LIBRARY_CONTACT_EMAIL", "").strip()

USER_AGENT = "BooksMCP/1.0.0"

if CONTACT_EMAIL:
    USER_AGENT += f" ({CONTACT_EMAIL})"

HEADERS = {
    "User-Agent": USER_AGENT,
    "Accept": "application/json",
}


# --- Rate Limiting ---

# Prevent multiple requests from running simultaneously
# within this server process.
request_lock = asyncio.Lock()


# --- HTTP Request Handler ---


async def make_request(
    endpoint: str,
    params: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Send a GET request to Open Library and return JSON data.

    Args:
        endpoint: API path, such as /search.json.
        params: Optional query parameters.

    Returns:
        The API response as a Python dictionary.

    Raises:
        HTTP errors if the request fails.
    """

    async with request_lock, httpx2.AsyncClient() as client:
        try:
            response = await client.get(
                f"{BASE_URL}{endpoint}",
                params=params,
                headers=HEADERS,
                timeout=30.0,
            )

            # Raise an exception for unsuccessful HTTP responses.
            response.raise_for_status()

            return response.json()

        finally:
            # Space out requests to respect API rate limits.
            await asyncio.sleep(1)
